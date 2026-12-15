"""第 1 级：交期可行性测算（无限产能，秒级）。

在有限产能排程之前，先回答「手上所有在制 + 新单能否按期」：
把订单沿工艺路线展开成工序链，每道工序工时 = 单件工时 × 数量 + 换型 2H + 首件 1H，
不考虑资源争抢，得到每张订单的**理论最早完工日**；再按工序类型汇总负荷，
除以该类「首选设备」可用产能（台数 × 日历分钟），输出超载工序热力图。

触发预警（与 insight.py 共用）：交期前 7 天未完成 → 黄；前 3 天 → 红；齐套前 3 天未备 → 橙。
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime

from sqlalchemy.orm import Session, joinedload

from . import models
from .engine.calendar import ShopCalendar

PLAN_DAYS = 14
SETUP_MINUTES = 120
FIRST_ARTICLE_MINUTES = 60


def feasibility_forecast(db: Session, now: datetime | None = None) -> dict:
    now = now or datetime.now()
    calendar = ShopCalendar(start=now, days=PLAN_DAYS)
    total_minutes = max(calendar.total_minutes, 1)

    # 首选设备产能（capabilities 中等级 == 1 的设备台数）
    preferred_count: dict[str, int] = defaultdict(int)
    machines = db.query(models.Machine).all()
    for m in machines:
        if m.status == "down":
            continue
        for ptype, level in (m.capabilities or {}).items():
            if level == 1:
                preferred_count[ptype] += 1

    load: dict[str, int] = defaultdict(int)  # 工序类型 -> 需求分钟
    orders = (
        db.query(models.Order)
        .options(joinedload(models.Order.product).joinedload(models.Product.routings))
        .filter(models.Order.status.in_(["open", "scheduled"]))
        .order_by(models.Order.due_date)
        .all()
    )

    per_order: list[dict] = []
    for order in orders:
        product = order.product
        release = calendar.to_wm(order.release_at or now)
        if order.material_ready_at:
            release = max(release, calendar.to_wm(order.material_ready_at))
        finish = release
        due = calendar.to_wm(order.due_date)
        steps = []
        for routing in sorted(product.routings, key=lambda r: r.seq):
            duration = max(10, int(round(routing.std_minutes * order.qty + routing.setup_minutes + routing.first_article_minutes)))
            load[routing.process_type] += duration
            finish += duration
            steps.append({
                "seq": routing.seq,
                "name": routing.name,
                "process_type": routing.process_type,
                "minutes": duration,
                "cumulative_end": calendar.to_datetime(finish).isoformat(timespec="minutes"),
            })
        slack = due - finish
        per_order.append({
            "production_no": order.code,
            "customer_order_no": order.customer_order_no,
            "product": product.code,
            "qty": order.qty,
            "due": order.due_date.isoformat(timespec="minutes"),
            "planned_due": order.planned_due_date.isoformat(timespec="minutes") if order.planned_due_date else None,
            "theoretical_finish": calendar.to_datetime(finish).isoformat(timespec="minutes"),
            "slack_minutes": slack,
            "feasible": slack >= 0,
            "steps": steps,
        })

    heat: list[dict] = []
    for ptype, demand in sorted(load.items(), key=lambda kv: -kv[1]):
        machines_count = preferred_count.get(ptype, 0)
        capacity = machines_count * total_minutes
        utilization = round(demand / capacity, 3) if capacity else (1.0 if demand else 0.0)
        heat.append({
            "process_type": ptype,
            "label": models.PROCESS_LABELS.get(ptype, ptype),
            "demand_minutes": demand,
            "preferred_machines": machines_count,
            "capacity_minutes": capacity,
            "utilization": utilization,
            "level": "高" if utilization >= 0.9 else ("中" if utilization >= 0.75 else "低"),
        })

    feasible = sum(1 for o in per_order if o["feasible"])
    return {
        "generated_at": now.isoformat(timespec="seconds"),
        "horizon_days": PLAN_DAYS,
        "orders": per_order,
        "summary": {
            "orders_total": len(per_order),
            "feasible": feasible,
            "infeasible": len(per_order) - feasible,
            "on_time_rate": round(feasible / len(per_order), 3) if per_order else 1.0,
            "overloaded_processes": [h for h in heat if h["level"] != "低"],
        },
        "load_heatmap": heat,
        "basis": f"无限产能口径：工时 = 单件工时×数量 + 换型 {SETUP_MINUTES // 60}H + 首件 {FIRST_ARTICLE_MINUTES // 60}H；"
                 "负荷按工序类型汇总除以首选设备台数 × 日历分钟。",
    }
