"""自动巡检：到点跑一个只读工具，把结果压成结构化「摘要卡」。

- 只用只读工具（`execute_tool(..., allow_write=False)`），**不调大模型**：无 Key 也能跑、不产生费用；
- 摘要全部由确定性规则给出，前端按统一结构（标题 / 结论 / 指标 / 表格 / 提示）渲染；
- 调度由守护线程轮询到期任务，认领用「比对 next_run_at 的原子更新」，多进程也不会重复跑；错过的时间点不补跑。
"""
from __future__ import annotations

import logging
import os
import threading
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from ..database import SessionLocal
from ..models_ext import AgentAutomation, AgentAutomationRun
from .tools import execute_tool

log = logging.getLogger("aps.agent.automation")

POLL_SECONDS = float(os.getenv("AGENT_AUTOMATION_POLL_SECONDS", "30"))
RUN_LIMIT = 12  # 表格最多保留的行数


def _pct(value: object, digits: int = 0) -> str:
    try:
        return f"{float(value) * 100:.{digits}f}%"
    except (TypeError, ValueError):
        return "-"


def _num(value: object, digits: int = 1) -> str:
    try:
        return f"{float(value):.{digits}f}"
    except (TypeError, ValueError):
        return "-"


def _day(minutes: object) -> str:
    try:
        return f"{float(minutes) / 1440:.1f} 天"
    except (TypeError, ValueError):
        return "-"


def _short(value: object) -> str:
    """ISO 时间 → MM-DD HH:MM。"""
    text = str(value or "")
    return text[5:16].replace("T", " ") if len(text) >= 16 else text


def _table(columns: list[str], rows: list[list[str]]) -> dict:
    return {"columns": columns, "rows": rows[:RUN_LIMIT], "truncated": max(0, len(rows) - RUN_LIMIT)}


# ---------------------------------------------------------------- 各类巡检的摘要

def _warnings(result: dict) -> dict:
    s = result.get("summary") or {}
    red, yellow, orange = int(s.get("red", 0)), int(s.get("yellow", 0)), int(s.get("orange", 0))
    rows: list[list[str]] = []
    for level, items in (("红", result.get("red") or []), ("黄", result.get("yellow") or []),
                         ("橙", result.get("orange") or [])):
        for it in items:
            rows.append([level, it.get("production_no", ""), it.get("product", ""), str(it.get("qty", "")),
                         _short(it.get("due")), f"{_num(it.get('days_left'))} 天", it.get("reason", "")])
    if red:
        headline, tone = f"{red} 张订单交期不足 3 天或已逾期，需要优先处置", "bad"
    elif yellow or orange:
        headline, tone = f"黄 {yellow} · 橙 {orange}，暂无红色预警", "warn"
    else:
        headline, tone = "所有在制订单交期充裕", "ok"
    return {
        "headline": headline, "tone": tone,
        "metrics": [
            {"label": "红", "value": str(red), "tone": "bad" if red else "mute"},
            {"label": "黄", "value": str(yellow), "tone": "warn" if yellow else "mute"},
            {"label": "橙", "value": str(orange), "tone": "orange" if orange else "mute"},
        ],
        "table": _table(["等级", "生产编号", "产品", "数量", "交期", "剩余", "原因"], rows),
        "followup": "上面这些预警里，哪几张订单最急？给我三条可执行的处置建议。",
    }


def _radar(result: dict) -> dict:
    risks = result.get("risks") or []
    high = [r for r in risks if r.get("level") == "高"]
    mid = [r for r in risks if r.get("level") == "中"]
    bottleneck = result.get("bottleneck") or []
    rows = [[r.get("warn_level") or r.get("level", ""), r.get("order_code", ""), _short(r.get("planned_end")),
             f"{_num(r.get('slack_days'))} 天", r.get("dominant_resource", ""), r.get("reason", "")] for r in risks]
    if high:
        headline, tone = f"{len(high)} 张订单处于高风险，首当其冲：{high[0].get('order_code', '')}", "bad"
    elif mid:
        headline, tone = f"{len(mid)} 张订单中等风险，整体可控", "warn"
    else:
        headline, tone = "交付风险雷达未发现中高风险订单", "ok"
    metrics = [
        {"label": "高风险", "value": str(len(high)), "tone": "bad" if high else "mute"},
        {"label": "中风险", "value": str(len(mid)), "tone": "warn" if mid else "mute"},
    ]
    if bottleneck:
        top = bottleneck[0]
        metrics.append({"label": f"瓶颈 {top.get('code', '')}", "value": _pct(top.get("utilization")),
                        "tone": "bad" if (top.get("utilization") or 0) >= 0.9 else "info"})
    return {
        "headline": headline, "tone": tone, "metrics": metrics,
        "table": _table(["等级", "订单", "预计完工", "余量", "主资源", "原因"], rows),
        "items": [str(s) for s in (result.get("suggestions") or [])[:3]],
        "followup": "高风险订单的风险点分别在哪？给我一个按优先级排序的处置清单。",
    }


def _capacity(result: dict) -> dict:
    days = result.get("days") or []
    summary = result.get("summary") or {}
    rows: list[list[str]] = []
    peaks: list[float] = []
    for d in days:
        util = d.get("utilization") or {}
        if not util:
            rows.append([_short(d.get("date")), "-", "-"])
            continue
        machine, value = max(util.items(), key=lambda kv: kv[1])
        peaks.append(float(value))
        rows.append([_short(d.get("date")), machine, _pct(value), _pct(sum(util.values()) / len(util))])
    peak = float(summary.get("peak") or (max(peaks) if peaks else 0))
    if peak >= 1.0:
        headline, tone = f"峰值负荷 {_pct(peak)}，已满载，插单会直接推迟其他订单", "bad"
    elif peak >= 0.85:
        headline, tone = f"峰值负荷 {_pct(peak)}，接近满载，建议预留缓冲", "warn"
    else:
        headline, tone = f"峰值负荷 {_pct(peak)}，产能有余量", "ok"
    return {
        "headline": headline, "tone": tone,
        "metrics": [
            {"label": "峰值负荷", "value": _pct(peak), "tone": tone},
            {"label": "日均峰值", "value": _pct(sum(peaks) / len(peaks)) if peaks else "-", "tone": "info"},
            {"label": "设备数", "value": str(len(summary.get("machines") or [])), "tone": "mute"},
        ],
        "table": _table(["日期", "最忙设备", "负荷", "全厂均值"], rows),
        "items": [str(summary.get("basis") or "")] if summary.get("basis") else [],
        "followup": "未来几天哪台设备最可能成为瓶颈？需要的话给我一个错峰或加班建议。",
    }


def _feasibility(result: dict) -> dict:
    orders = result.get("orders") or []
    summary = result.get("summary") or {}
    infeasible = [o for o in orders if not o.get("feasible")]
    heat = result.get("load_heatmap") or []
    overloaded = [h for h in heat if h.get("level") != "低"]
    rows = [[o.get("production_no", ""), o.get("product", ""), _short(o.get("theoretical_finish")),
             _short(o.get("due")), _day(o.get("slack_minutes")), "可行" if o.get("feasible") else "不可行"]
            for o in sorted(orders, key=lambda o: o.get("slack_minutes", 0))]
    if infeasible:
        headline, tone = f"{len(infeasible)} 张订单在无限产能下也排不进交期", "bad"
    elif overloaded:
        headline, tone = f"交期全部可行，但 {len(overloaded)} 类工序负荷偏高", "warn"
    else:
        headline, tone = f"{len(orders)} 张订单交期全部可行", "ok"
    return {
        "headline": headline, "tone": tone,
        "metrics": [
            {"label": "可行", "value": str(summary.get("feasible", 0)), "tone": "ok"},
            {"label": "不可行", "value": str(summary.get("infeasible", 0)), "tone": "bad" if infeasible else "mute"},
            {"label": "超载工序", "value": str(len(overloaded)), "tone": "warn" if overloaded else "mute"},
        ],
        "table": _table(["生产编号", "产品", "理论完工", "交期", "余量", "结论"], rows),
        "items": [f"{h.get('label') or h.get('process_type')} 负荷 {_pct(h.get('utilization'))}" for h in overloaded[:4]],
        "followup": "不可行的订单卡在哪道工序？有没有靠调整工艺或外协解决的空间？",
    }


def _kpi(result: dict) -> dict:
    version = result.get("version") or {}
    kpis = result.get("kpis") or {}
    progress = result.get("progress") or {}
    if not version:
        return {"headline": "还没有排产版本，先排一次产", "tone": "mute", "metrics": [], "table": {"columns": [], "rows": [], "truncated": 0},
                "followup": "帮我排一次产。"}
    late = int(kpis.get("orders_late") or 0)
    rate = float(kpis.get("on_time_rate") or 0)
    if late:
        headline, tone = f"版本 #{version.get('id')} 按期率 {_pct(rate)}，拖期 {late} 单", "warn" if rate >= 0.8 else "bad"
    else:
        headline, tone = f"版本 #{version.get('id')} 全部订单按期", "ok"
    return {
        "headline": headline, "tone": tone,
        "metrics": [
            {"label": "按期率", "value": _pct(rate), "tone": "ok" if rate >= 0.95 else ("warn" if rate >= 0.8 else "bad")},
            {"label": "拖期", "value": f"{late} 单", "tone": "bad" if late else "mute"},
            {"label": "完工跨度", "value": f"{_num(kpis.get('makespan_hours'))} h", "tone": "info"},
            {"label": "进度", "value": _pct(progress.get("progress_rate")), "tone": "info"},
        ],
        "table": _table(["指标", "数值"], [
            ["订单总数", str(kpis.get("orders_total", 0))],
            ["最大拖期", f"{_num((kpis.get('max_tardiness_min') or 0) / 1440)} 天"],
            ["瓶颈设备", f"{kpis.get('bottleneck', {}).get('code', '-')} {_pct(kpis.get('bottleneck', {}).get('utilization'))}"],
            ["求解器", f"{version.get('solver', '-')} · {_num(version.get('solve_seconds'))}s"],
        ]),
        "followup": "当前版本的拖期订单有哪些？瓶颈设备还能怎么挖潜？",
    }


def _dispatch(result: dict) -> dict:
    cards = result.get("cards") or []
    summary = result.get("summary") or {}
    overdue = int(summary.get("overdue") or 0)
    changeovers = int(summary.get("changeovers") or 0)
    status_label = {"planned": "待开工", "doing": "加工中", "done": "已完工"}
    rows = [[c.get("machine", ""), c.get("order_code", ""), f"{c.get('seq', '')} {c.get('op_name', '')}".strip(),
             f"{_short(c.get('start'))} → {_short(c.get('end'))[-5:]}", status_label.get(c.get("status"), c.get("status", "")),
             "换型" if c.get("changeover") else ""] for c in cards]
    if overdue:
        headline, tone = f"今日 {summary.get('tasks', 0)} 项派工，其中 {overdue} 项已逾期未完工", "bad"
    else:
        headline, tone = f"今日 {summary.get('tasks', 0)} 项派工，节奏正常", "ok"
    return {
        "headline": headline, "tone": tone,
        "metrics": [
            {"label": "派工项", "value": str(summary.get("tasks", 0)), "tone": "info"},
            {"label": "逾期", "value": str(overdue), "tone": "bad" if overdue else "mute"},
            {"label": "换型", "value": str(changeovers), "tone": "warn" if changeovers else "mute"},
        ],
        "table": _table(["设备", "订单", "工序", "时间", "状态", "备注"], rows),
        "followup": "今天逾期或换型最多的设备是哪几台？要不要调整派工顺序？",
    }


def _oee(result: dict) -> dict:
    overall = result.get("overall") or {}
    machines = result.get("machines") or []
    if not overall:
        return {"headline": str(result.get("basis") or "暂无 OEE 数据"), "tone": "mute", "metrics": [],
                "table": {"columns": [], "rows": [], "truncated": 0}, "followup": "先排一次产再看 OEE。"}
    value = float(overall.get("oee") or 0)
    if value >= 0.75:
        headline, tone = f"整体 OEE {_pct(value)}，处于健康区间", "ok"
    elif value >= 0.6:
        headline, tone = f"整体 OEE {_pct(value)}，有提升空间", "warn"
    else:
        headline, tone = f"整体 OEE {_pct(value)}，偏低", "bad"
    rows = [[m.get("machine", ""), _pct(m.get("oee")), _pct(m.get("availability")), _pct(m.get("performance")),
             _pct(m.get("quality")), f"{_num(m.get('scheduled_hours'))} h"] for m in sorted(machines, key=lambda m: m.get("oee", 0))]
    return {
        "headline": headline, "tone": tone,
        "metrics": [
            {"label": "OEE", "value": _pct(value), "tone": tone},
            {"label": "可用率", "value": _pct(overall.get("availability")), "tone": "info"},
            {"label": "性能率", "value": _pct(overall.get("performance")), "tone": "info"},
            {"label": "良品率", "value": _pct(overall.get("quality")), "tone": "info"},
        ],
        "table": _table(["设备", "OEE", "可用率", "性能率", "良品率", "计划工时"], rows),
        "followup": "OEE 最低的几台设备问题出在可用率、性能率还是良品率？分别怎么改善？",
    }


def _advice(result: dict) -> dict:
    preview = result.get("preview") or {}
    factors = result.get("factors") or []
    confidence = float(result.get("confidence") or 0)
    rows = [[f.get("name", ""), f.get("value", ""), f.get("reading", "")] for f in factors]
    return {
        "headline": f"推荐「{result.get('label', '')}」策略：{result.get('rationale', '')}",
        "tone": "info",
        "metrics": [
            {"label": "推荐策略", "value": str(result.get("label", "-")), "tone": "info"},
            {"label": "置信度", "value": _pct(confidence), "tone": "ok" if confidence >= 0.7 else "warn"},
            {"label": "预演按期率", "value": _pct(preview.get("on_time_rate")), "tone": "info"},
            {"label": "预演拖期", "value": f"{preview.get('orders_late', 0)} 单", "tone": "warn" if preview.get("orders_late") else "mute"},
        ],
        "table": _table(["因子", "现状", "解读"], rows),
        "followup": f"按推荐的{result.get('label', '')}策略排一次产，然后告诉我结果有什么变化。",
    }


KINDS: dict[str, dict] = {
    "warnings": {"label": "三级交期预警", "description": "扫描在制订单，按红 / 黄 / 橙给出交期与齐套预警。",
                 "tool": "get_warnings", "args": {}, "digest": _warnings, "icon": "alert"},
    "radar": {"label": "交付风险雷达", "description": "逐单风险等级与主因、瓶颈设备排队、技能单点。",
              "tool": "get_risk_radar", "args": {}, "digest": _radar, "icon": "activity"},
    "capacity": {"label": "产能负荷预测", "description": "未来 7 天逐日设备负荷与峰值。",
                 "tool": "get_capacity", "args": {"days": 7}, "digest": _capacity, "icon": "gauge"},
    "feasibility": {"label": "交期可行性测算", "description": "无限产能下每单理论完工日与超载工序。",
                    "tool": "get_feasibility", "args": {}, "digest": _feasibility, "icon": "target"},
    "kpi": {"label": "排产 KPI", "description": "当前版本的按期率、拖期、完工跨度与进度。",
            "tool": "get_kpi", "args": {}, "digest": _kpi, "icon": "chart"},
    "dispatch": {"label": "今日派工单", "description": "当日各设备派工、逾期与换型情况。",
                 "tool": "get_dispatch", "args": {}, "digest": _dispatch, "icon": "clipboard"},
    "oee": {"label": "设备 OEE", "description": "整体与逐台设备的可用率 / 性能率 / 良品率。",
            "tool": "get_oee", "args": {}, "digest": _oee, "icon": "gauge"},
    "advice": {"label": "排产策略推荐", "description": "按当前工况推荐排产策略与可解释因子。",
               "tool": "get_strategy_advice", "args": {}, "digest": _advice, "icon": "sparkles"},
}

WEEKDAY_LABELS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def describe_kinds() -> list[dict]:
    return [{"key": k, "label": v["label"], "description": v["description"], "icon": v["icon"]} for k, v in KINDS.items()]


# ---------------------------------------------------------------- 运行

def run_kind(db: Session, kind: str) -> dict:
    """执行一种巡检，返回统一结构的摘要卡（失败时 ok=False，headline 为原因）。"""
    spec = KINDS.get(kind)
    if spec is None:
        raise KeyError(kind)
    result = execute_tool(spec["tool"], db, spec["args"], allow_write=False)
    if result.get("error"):
        return {"ok": False, "kind": kind, "title": spec["label"], "tone": "bad",
                "headline": str(result["error"]), "metrics": [],
                "table": {"columns": [], "rows": [], "truncated": 0}, "items": [],
                "followup": "", "generated_at": datetime.now().isoformat(timespec="seconds")}
    digest = spec["digest"](result)
    digest.update(ok=True, kind=kind, title=spec["label"], generated_at=datetime.now().isoformat(timespec="seconds"))
    digest.setdefault("items", [])
    digest.setdefault("table", {"columns": [], "rows": [], "truncated": 0})
    return digest


def next_run(time_of_day: str, weekdays: list[int] | None, after: datetime) -> datetime | None:
    """after 之后的下一个执行时刻；weekdays 为空表示每天。格式非法返回 None。"""
    try:
        hour, minute = (int(x) for x in str(time_of_day or "").split(":", 1))
        if not (0 <= hour < 24 and 0 <= minute < 60):
            return None
    except (TypeError, ValueError):
        return None
    days = {int(d) for d in (weekdays or []) if 0 <= int(d) <= 6}
    for offset in range(0, 8):
        date = after.date() + timedelta(days=offset)
        if days and date.weekday() not in days:
            continue
        candidate = datetime.combine(date, datetime.min.time()).replace(hour=hour, minute=minute)
        if candidate > after:
            return candidate
    return None


def record_run(db: Session, automation: AgentAutomation, trigger: str, digest: dict) -> AgentAutomationRun:
    status = "ok" if digest.get("ok") else "error"
    run = AgentAutomationRun(automation_id=automation.id, ran_at=datetime.now(), trigger=trigger,
                             status=status, summary=str(digest.get("headline") or ""), digest=digest)
    db.add(run)
    automation.last_run_at = run.ran_at
    automation.last_status = status
    automation.last_summary = run.summary
    automation.updated_at = run.ran_at
    db.commit()
    db.refresh(run)
    return run


def run_automation(db: Session, automation: AgentAutomation, trigger: str = "manual") -> AgentAutomationRun:
    """立即执行一次巡检并留痕（手动触发或调度触发共用）。"""
    try:
        digest = run_kind(db, automation.kind)
    except Exception as exc:  # noqa: BLE001 巡检失败不影响调度循环
        log.exception("巡检失败 automation=%s kind=%s", automation.id, automation.kind)
        digest = {"ok": False, "kind": automation.kind,
                  "title": KINDS.get(automation.kind, {}).get("label", automation.kind),
                  "tone": "bad", "headline": f"巡检失败：{exc}", "metrics": [],
                  "table": {"columns": [], "rows": [], "truncated": 0}, "items": [], "followup": "",
                  "generated_at": datetime.now().isoformat(timespec="seconds")}
    return record_run(db, automation, trigger, digest)


def run_due(db: Session, now: datetime | None = None) -> int:
    """执行所有到期任务，返回实际执行数。

    认领用「id + 原 next_run_at + enabled」的原子 UPDATE：多进程同时轮询也只有一个能认领成功。
    """
    now = now or datetime.now()
    due = (db.query(AgentAutomation)
           .filter(AgentAutomation.enabled.is_(True), AgentAutomation.next_run_at.isnot(None),
                   AgentAutomation.next_run_at <= now)
           .order_by(AgentAutomation.next_run_at)
           .limit(20)
           .all())
    executed = 0
    for automation in due:
        following = next_run(automation.time_of_day, automation.weekdays, now)
        claimed = (db.query(AgentAutomation)
                   .filter(AgentAutomation.id == automation.id,
                           AgentAutomation.enabled.is_(True),
                           AgentAutomation.next_run_at == automation.next_run_at)
                   .update({"next_run_at": following}, synchronize_session=False))
        db.commit()
        if not claimed:
            continue
        db.refresh(automation)
        run_automation(db, automation, trigger="schedule")
        executed += 1
    return executed


# ---------------------------------------------------------------- 调度线程

_thread: threading.Thread | None = None
_stop = threading.Event()


def enabled() -> bool:
    return os.getenv("AGENT_AUTOMATION_ENABLED", "1") == "1"


def _loop() -> None:
    while not _stop.wait(POLL_SECONDS):
        db = SessionLocal()
        try:
            run_due(db)
        except Exception:  # noqa: BLE001 单次失败不影响后续轮询
            log.exception("自动巡检轮询失败")
        finally:
            db.close()


def start_scheduler() -> None:
    """启动守护线程（幂等；AGENT_AUTOMATION_ENABLED=0 时不启动）。"""
    global _thread
    if not enabled() or (_thread is not None and _thread.is_alive()):
        return
    _stop.clear()
    _thread = threading.Thread(target=_loop, name="agent-automation", daemon=True)
    _thread.start()
    log.info("自动巡检调度已启动（轮询 %.0fs）", POLL_SECONDS)


def stop_scheduler() -> None:
    global _thread
    _stop.set()
    if _thread is not None and _thread.is_alive():
        _thread.join(timeout=5)
    _thread = None


# ---------------------------------------------------------------- 序列化

def serialize_automation(row: AgentAutomation) -> dict:
    return {
        "id": row.id,
        "name": row.name,
        "kind": row.kind,
        "label": KINDS.get(row.kind, {}).get("label", row.kind),
        "time_of_day": row.time_of_day,
        "weekdays": row.weekdays or [],
        "enabled": bool(row.enabled),
        "next_run_at": row.next_run_at.isoformat(timespec="seconds") if row.next_run_at else None,
        "last_run_at": row.last_run_at.isoformat(timespec="seconds") if row.last_run_at else None,
        "last_status": row.last_status or "",
        "last_summary": row.last_summary or "",
        "created_at": row.created_at.isoformat(timespec="seconds"),
    }


def serialize_run(row: AgentAutomationRun) -> dict:
    return {
        "id": row.id,
        "automation_id": row.automation_id,
        "ran_at": row.ran_at.isoformat(timespec="seconds"),
        "trigger": row.trigger,
        "status": row.status,
        "summary": row.summary or "",
        "digest": row.digest or {},
    }
