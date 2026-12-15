"""AI 决策层之二：交付风险雷达、瓶颈诊断与三级交期预警。

预警口径对齐调研结论：
- 双口径并行：客户要求交期（due，KPI 验收口径）与内部承诺交期（planned_due）；
- 交期前 7 天未完成 → 黄；前 3 天 → 红；齐套前 3 天未备 → 橙。
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime

from sqlalchemy.orm import Session

from .. import models
from ..engine.calendar import ShopCalendar
from ..engine.model import Problem

DAY = 24 * 60


def risk_radar(problem: Problem, assignments: dict[str, dict], calendar: ShopCalendar, metrics: dict) -> dict:
    tasks = {t.key: t for t in problem.tasks}
    by_order: dict[int, list] = defaultdict(list)
    for task in problem.tasks:
        by_order[task.order_id].append(task)

    risks = []
    for order_id, items in by_order.items():
        assign = [assignments.get(t.key) for t in items]
        if any(a is None for a in assign):
            risks.append(
                {
                    "order_id": order_id,
                    "order_code": items[0].order_code,
                    "level": "高",
                    "warn_level": "红",
                    "reason": "存在无法满足设备能力或人员技能的工序，当前未排入计划",
                }
            )
            continue
        last = max(assign, key=lambda a: a["end"])
        due = items[0].due
        planned_due = items[0].planned_due or due
        slack = due - last["end"]          # 客户要求交期口径
        slack_planned = planned_due - last["end"]  # 内部承诺口径
        if slack < 0:
            level, warn = "高", "红"
            reason = f"预计晚于客户交期 {abs(slack) / DAY:.1f} 天完成"
        elif slack < 3 * DAY:
            level, warn = "高", "红"
            reason = f"距客户交期仅 {slack / DAY:.1f} 天，交期前 3 天预警"
        elif slack < 7 * DAY:
            level, warn = "中", "黄"
            reason = f"距客户交期 {slack / DAY:.1f} 天，交期前 7 天预警"
        else:
            level, warn = "低", "—"
            reason = f"交期缓冲 {slack / DAY:.1f} 天"

        load_by_machine = defaultdict(int)
        for a in assign:
            load_by_machine[a["machine_id"]] += a["end"] - a["start"]
        top_machine = max(load_by_machine.items(), key=lambda kv: kv[1])
        machine = problem.machines[top_machine[0]]
        risks.append(
            {
                "order_id": order_id,
                "order_code": items[0].order_code,
                "product": items[0].product_code,
                "qty": items[0].quantity,
                "due": calendar.to_datetime(due).strftime("%m-%d %H:%M"),
                "planned_due": calendar.to_datetime(planned_due).strftime("%m-%d %H:%M"),
                "planned_end": calendar.to_datetime(last["end"]).strftime("%m-%d %H:%M"),
                "slack_days": round(slack / DAY, 1),
                "slack_planned_days": round(slack_planned / DAY, 1),
                "level": level,
                "warn_level": warn,
                "reason": reason,
                "dominant_resource": machine.code,
                "dominant_minutes": top_machine[1],
            }
        )

    risks.sort(key=lambda r: ({"高": 0, "中": 1, "低": 2}[r["level"]], r.get("slack_days", 0)))

    bottleneck = []
    for code, util in metrics["kpis"].get("utilization", {}).items():
        queue_hours = 0.0
        if util >= 0.999:
            queue_hours = 8.0
        elif util > 0.6:
            queue_hours = round((util / (1 - util)) * 1.5, 2)
        bottleneck.append(
            {
                "code": code,
                "utilization": util,
                "queue_hours": queue_hours,
                "level": "高" if util >= 0.9 else ("中" if util >= 0.75 else "低"),
            }
        )
    bottleneck.sort(key=lambda b: b["utilization"], reverse=True)

    gap = []
    for task in problem.tasks:
        if len(task.eligible_operators) <= 1:
            gap.append({"process_type": task.process_type, "order_code": task.order_code,
                        "note": "仅 1 名合格人员，缺勤即工序停摆"})
    unique_gap = {(g["process_type"], g["note"]): g for g in gap}

    suggestions = []
    if risks and risks[0]["level"] == "高":
        suggestions.append(f"优先处理高风险订单 {risks[0]['order_code']}，可拆批或调整瓶颈设备班次。")
    if bottleneck and bottleneck[0]["utilization"] >= 0.85:
        suggestions.append(f"{bottleneck[0]['code']} 负荷偏高，建议预留 10%~15% 产能作为插单缓冲。")
    if unique_gap:
        suggestions.append("存在单点技能依赖，建议安排跨岗培训或师徒带岗，形成第二合格人。")
    if not suggestions:
        suggestions.append("当前计划处于健康区间，保持每周滚动重排与日报工即可。")

    return {
        "risks": risks,
        "bottleneck": bottleneck[:5],
        "skill_gaps": list(unique_gap.values())[:5],
        "suggestions": suggestions,
    }


def due_warnings(db: Session, now: datetime | None = None) -> dict:
    """三级交期预警（红/黄/橙），直接扫描在制订单，供看板/电子屏展示。"""
    now = now or datetime.now()
    red, yellow, orange = [], [], []
    orders = (
        db.query(models.Order)
        .filter(models.Order.status.in_(["open", "scheduled"]))
        .order_by(models.Order.due_date)
        .all()
    )
    for o in orders:
        due = o.due_date
        days_left = (due - now).total_seconds() / 86400
        material_ready = o.material_ready_at is None or o.material_ready_at <= now
        item = {
            "production_no": o.code,
            "customer_order_no": o.customer_order_no,
            "product": o.product.code if o.product else "",
            "qty": o.qty,
            "due": due.isoformat(timespec="minutes"),
            "planned_due": o.planned_due_date.isoformat(timespec="minutes") if o.planned_due_date else None,
            "days_left": round(days_left, 1),
            "priority": o.priority,
            "customer": o.customer,
        }
        if days_left < 0:
            item["reason"] = f"已逾期 {abs(days_left):.1f} 天"
            red.append(item)
        elif days_left <= 3:
            item["reason"] = f"交期前 {days_left:.1f} 天"
            red.append(item)
        elif days_left <= 7:
            item["reason"] = f"交期前 {days_left:.1f} 天"
            yellow.append(item)
        if not material_ready and days_left <= 3:
            item["reason"] = "齐套/程序未就绪，交期前 3 天齐套预警"
            orange.append(item)
    return {
        "generated_at": now.isoformat(timespec="seconds"),
        "red": red,
        "yellow": yellow,
        "orange": orange,
        "summary": {"red": len(red), "yellow": len(yellow), "orange": len(orange)},
    }
