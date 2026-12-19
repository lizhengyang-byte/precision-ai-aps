"""业务服务层 v2：把数据库主数据翻译成排产问题，执行求解并落库版本。

对齐真实车间口径：
- 双日历：设备按 24H×6 天连续计产能；人员每日 04:00-08:00 无人窗口作为不可用区间；
- 能力匹配：按设备 capabilities（工序类型 -> 优先等级）选设备，补位设备计入罚项；
- 一人多机看管比：Operator.machines_per_person 进入硬约束；
- 三段冻结 + 最小扰动：已开工/即将开工工序冻结；2—7 日内半冻结（只平移不换机，高罚项）；
  7 日外自由重排（低罚项）。每次重排新建版本，parent_id 形成版本链。
"""

from __future__ import annotations

import os
from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy.orm import Session, joinedload

from . import models
from .ai.strategy import recommend_strategy
from .domain import BusinessRuleError
from .engine.calendar import ShopCalendar
from .engine.cpsat_solver import solve_cpsat
from .engine.heuristic import solve_heuristic
from .engine.metrics import compute_metrics
from .engine.model import FixedAssignment, Operator, Problem, Task, WorkCenter

PRIORITY_WEIGHT = {1: 5, 2: 15, 3: 40}
PRIORITY_LABEL = {1: "普通", 2: "较高", 3: "紧急"}
FREEZE_HORIZON_MINUTES = int(os.getenv("FREEZE_HORIZON_MINUTES", "120"))
PLAN_DAYS = int(os.getenv("PLAN_DAYS", "14"))
SEMI_FREEZE_DAYS = int(os.getenv("SEMI_FREEZE_DAYS", "7"))
FREE_DISTURBANCE_WEIGHT = 10     # 自由区：每移动一个 job 的扰动成本
SEMI_DISTURBANCE_WEIGHT = 200    # 半冻结区：只允许平移、不允许换机，扰动成本高


def _event_blocks(db: Session, calendar: ShopCalendar):
    mblocks = defaultdict(list)
    wblocks = defaultdict(list)
    now = datetime.now()
    for event in db.query(models.EventLog).filter(models.EventLog.active.is_(True)).all():
        end = event.end or (now.replace(hour=20, minute=0) + timedelta(days=3))
        begin_wm, end_wm = calendar.block(event.start, end)
        payload = event.payload or {}
        if event.kind in ("breakdown", "maintenance") and payload.get("machine_code"):
            mblocks[payload["machine_code"]].append((begin_wm, end_wm))
        if event.kind == "leave" and payload.get("worker_name"):
            wblocks[payload["worker_name"]].append((begin_wm, end_wm))
    return mblocks, wblocks


def _zone(start_wm: int, freeze_minutes: int) -> str:
    """三段冻结区判定（生产分钟坐标）。"""
    if start_wm <= freeze_minutes:
        return "frozen"
    if start_wm <= SEMI_FREEZE_DAYS * 24 * 60:
        return "semi"
    return "free"


def build_problem(db: Session, now: datetime | None = None, freeze: bool = True,
                  version: models.ScheduleVersion | None = None,
                  freeze_horizon_minutes: int | None = None) -> tuple[Problem, ShopCalendar]:
    now = now or datetime.now()
    horizon_minutes = FREEZE_HORIZON_MINUTES if freeze_horizon_minutes is None else freeze_horizon_minutes
    calendar = ShopCalendar(start=now, days=PLAN_DAYS)  # 设备日历：24H × 六天
    horizon = calendar.total_minutes
    now_wm = 0

    event_mblocks, event_wblocks = _event_blocks(db, calendar)

    machines: dict[int, WorkCenter] = {}
    by_code: dict[str, int] = {}
    for m in db.query(models.Machine).all():
        blocks = list(event_mblocks.get(m.code, []))
        if m.status == "down":
            blocks.append((0, horizon))
        machines[m.id] = WorkCenter(
            id=m.id, code=m.code, name=m.name, machine_type=m.machine_type,
            axis_type=m.axis_type, workshop=m.workshop,
            precision_grade=m.precision_grade, efficiency=m.efficiency,
            capabilities=dict(m.capabilities or {}), blocks=blocks,
        )
        by_code[m.code] = m.id

    operators: dict[int, Operator] = {}
    operator_by_name: dict[str, int] = {}
    for w in db.query(models.Worker).all():
        blocks = list(event_wblocks.get(w.name, []))
        if not w.active:
            blocks.append((0, horizon))
        operators[w.id] = Operator(
            id=w.id, code=w.code, name=w.name, level=w.level,
            skills=dict(w.skills or {}), machines_per_person=max(1, w.machines_per_person or 1),
            workshop=w.workshop, shift_group=w.shift_group, blocks=blocks,
        )
        operator_by_name[w.name] = w.id

    # 人员每日 04:00-08:00 无人窗口
    for oid in operators:
        operators[oid].blocks.extend(calendar.unattended_gap_blocks())

    # 冻结：执行基线中已开工 / 已完工，以及冻结窗口内即将开工的工序
    fixed: list[FixedAssignment] = []
    fixed_ends: dict[str, int] = {}
    status_keep: dict[str, dict] = {}
    prev_info: dict[str, dict] = {}
    execution_baseline = None
    schedulable_order_ids = {
        row.id for row in db.query(models.Order.id)
        .filter(models.Order.status.in_(["open", "scheduled"])).all()
    }
    if version is not None:
        from .execution import published_version

        execution_baseline = version if version.status == "published" else published_version(db)
        for a in version.assignments:
            start_wm = calendar.to_wm(a.start)
            dur = max(1, int((a.end - a.start).total_seconds() // 60))
            prev_info[a.task_key] = {"start": start_wm, "machine_id": a.machine_id, "operator_id": a.operator_id}
        # 无论正在基于哪份草稿试算，已发生报工只能来自唯一已发布执行基线。
        for a in (execution_baseline.assignments if execution_baseline else []):
            if a.order_id not in schedulable_order_ids:
                continue
            # 已交付订单不再回放进计划；非终检完工的待检订单仍需保留质量闭环。
            if a.status in ("doing", "done") or a.good_qty or a.scrap_qty or a.actual_minutes:
                status_keep[a.task_key] = {
                    "status": a.status,
                    "good_qty": a.good_qty,
                    "scrap_qty": a.scrap_qty,
                    "actual_start": a.actual_start,
                    "actual_end": a.actual_end,
                    "actual_minutes": a.actual_minutes,
                }
        for a in (execution_baseline.assignments if execution_baseline else []):
            if a.order_id not in schedulable_order_ids:
                continue
            start_wm = calendar.to_wm(a.start)
            dur = max(1, int((a.end - a.start).total_seconds() // 60))
            if freeze and (a.status in ("doing", "done") or a.start <= now + timedelta(minutes=horizon_minutes)):
                if a.status == "done":
                    # 完工工序只交棒给后道，不能把历史计划整段重新映射到当前产能。
                    fixed.append(FixedAssignment(key=a.task_key, machine_id=a.machine_id,
                                                operator_id=a.operator_id, start=0, duration=0))
                    fixed_ends[a.task_key] = 0
                    continue
                actual_start = a.actual_start or a.start
                start_wm = calendar.to_wm(actual_start)
                if a.status == "doing":
                    # 实际在制工作只能按剩余量预留，不能把过期计划整段搬到当前。
                    # 尚无剩余量采集字段时明确采用一个生产班次的保守值，后续由终端剩余工时替代。
                    remaining_minutes = 480
                    if a.end > now:
                        planned_remaining = calendar.to_wm(a.end)
                        remaining_minutes = min(remaining_minutes, max(1, planned_remaining))
                    finish_wm = start_wm + remaining_minutes
                    dur = max(1 if actual_start < now else 0, finish_wm - start_wm)
                else:
                    dur = max(0, min(dur, calendar.total_minutes - start_wm))
                fixed.append(
                    FixedAssignment(key=a.task_key, machine_id=a.machine_id,
                                    operator_id=a.operator_id, start=start_wm, duration=dur)
                )
                fixed_ends[a.task_key] = start_wm + dur

    tasks: list[Task] = []
    warnings: list[str] = []
    semi_frozen: set[str] = set()
    orders = (
        db.query(models.Order)
        .options(joinedload(models.Order.product).joinedload(models.Product.routings))
        .filter(models.Order.status.in_(["open", "scheduled"]))
        .order_by(models.Order.due_date)
        .all()
    )
    for order in orders:
        product = order.product
        due = calendar.to_wm(order.due_date)
        planned_due = calendar.to_wm(order.planned_due_date) if order.planned_due_date else due
        release = max(now_wm, calendar.to_wm(order.release_at or now))
        if order.material_ready_at:
            release = max(release, calendar.to_wm(order.material_ready_at))
        for routing in sorted(product.routings, key=lambda r: r.seq):
            key = f"{order.code}-{routing.seq}"
            duration = int(round(routing.std_minutes * order.qty + routing.setup_minutes + routing.first_article_minutes))
            duration = max(10, duration)
            eligible_m: list[int] = []
            machine_penalty: dict[int, int] = {}
            for mid, m in machines.items():
                level = m.capabilities.get(routing.process_type)
                if level and m.precision_grade >= routing.min_precision:
                    eligible_m.append(mid)
                    machine_penalty[mid] = max(0, level - 1)  # 首选 0 / 补位 1 / 紧急 2
            eligible_w = [
                oid for oid, o in operators.items()
                if o.skills.get(routing.process_type, 0) >= routing.required_level
            ]
            if not eligible_m:
                warnings.append(f"{key} {routing.name}：无满足能力/精度({routing.min_precision})的{routing.process_type}设备")
            if not eligible_w:
                warnings.append(f"{key} {routing.name}：无技能等级≥{routing.required_level}的{routing.process_type}人员")
            min_start = release
            if routing.seq > 1:
                prev = f"{order.code}-{routing.seq - 1}"
                if prev in fixed_ends:
                    min_start = max(min_start, fixed_ends[prev])
            base_weight = PRIORITY_WEIGHT.get(order.priority, 10)
            aging = max(0, min(30, (now_wm - due) // 120)) if due < now_wm else 0

            # 最小扰动 / 半冻结
            prev_start = None
            disturbance_weight = 0
            prev_a = prev_info.get(key)
            if prev_a:
                prev_start = prev_a["start"]
                zone = _zone(prev_start, horizon_minutes) if freeze else "free"
                if zone == "semi" and prev_a["machine_id"] in eligible_m:
                    # 半冻结：锁定设备，仅允许平移
                    eligible_m = [prev_a["machine_id"]]
                    semi_frozen.add(key)
                    disturbance_weight = SEMI_DISTURBANCE_WEIGHT
                elif zone == "free":
                    disturbance_weight = FREE_DISTURBANCE_WEIGHT

            tasks.append(
                Task(
                    key=key, order_id=order.id, order_code=order.code,
                    product_code=product.code, product_family=product.family,
                    seq=routing.seq, name=routing.name, process_type=routing.process_type,
                    duration=duration, quantity=order.qty, required_level=routing.required_level,
                    min_start=min_start, due=due, planned_due=planned_due,
                    priority=order.priority, weight=base_weight + aging,
                    eligible_machines=eligible_m, eligible_operators=eligible_w,
                    machine_penalty=machine_penalty,
                    setup_minutes=routing.setup_minutes,
                    first_article_minutes=routing.first_article_minutes,
                    outsourced=routing.is_outsourced,
                    prev_start=prev_start, disturbance_weight=disturbance_weight,
                )
            )

    problem = Problem(tasks=tasks, machines=machines, operators=operators,
                      horizon=horizon, fixed=fixed,
                      windows=[(s, e) for s, e, _, _ in calendar.segments],
                      warnings=warnings, now=now_wm, semi_frozen=semi_frozen)
    problem.status_keep = status_keep  # type: ignore[attr-defined]
    return problem, calendar


def create_event(db: Session, *, kind: str, payload: dict, message: str,
                  duration_minutes: int | None, actor, ip: str = "") -> models.EventLog:
    """事件登记与审计同一事务；自动重排作为后续独立草稿事务。"""
    from .ops import add_audit

    if kind not in ("breakdown", "leave", "maintenance", "insert", "quantity", "outsource"):
        raise BusinessRuleError("未知事件类型", 400)
    if duration_minutes is not None and duration_minutes <= 0:
        raise BusinessRuleError("持续分钟必须大于 0", 400)
    if kind in ("breakdown", "maintenance"):
        machine_code = str(payload.get("machine_code") or "").strip()
        machine = db.query(models.Machine).filter(models.Machine.code == machine_code).first()
        if machine is None:
            raise BusinessRuleError("事件涉及的设备编号不存在", 400)
        payload = {**payload, "machine_code": machine_code}
    if kind == "leave":
        worker_name = str(payload.get("worker_name") or "").strip()
        if not db.query(models.Worker).filter(models.Worker.name == worker_name, models.Worker.active.is_(True)).first():
            raise BusinessRuleError("事件涉及的人员不存在或已停用", 400)
        payload = {**payload, "worker_name": worker_name}
    now = datetime.now()
    event = models.EventLog(kind=kind, payload=payload, message=message, start=now,
                            end=now + timedelta(minutes=duration_minutes) if duration_minutes else None,
                            active=True)
    try:
        db.add(event)
        db.flush()
        add_audit(db, actor, "event.created", f"event#{event.id}",
                  {"kind": kind, "message": message, "payload": payload}, ip)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return event


def run_schedule(db: Session, strategy: str = "auto", time_limit: float = 20.0,
                 note: str = "", freeze: bool = True, parent_id: int | None = None,
                 actor=None, ip: str = "") -> dict:
    latest = current_version(db)
    planning_base = None
    if freeze:
        from .execution import published_version

        # 试算以唯一发布基线为现场实绩来源；无发布基线时仅试算，仍不直接下发。
        planning_base = published_version(db) or latest
    advice = None
    if strategy == "auto":
        preview_problem, _ = build_problem(db, freeze=False)
        advice = recommend_strategy(preview_problem)
        strategy = advice["strategy"]
        weights = advice["weights"]
    else:
        weights = None

    problem, calendar = build_problem(db, freeze=freeze, version=planning_base,
                                      freeze_horizon_minutes=FREEZE_HORIZON_MINUTES if freeze else 0)
    if strategy == "changeover":
        result = solve_heuristic(problem, group_families=True)
    else:
        result = solve_cpsat(problem, weights=weights, time_limit=time_limit)
        if not result:
            result = solve_heuristic(problem)
            result["status"] = "NO_SOLVER→HEURISTIC"
        elif result["status"] not in ("OPTIMAL", "FEASIBLE") or not result["assignments"]:
            # 没有可行 incumbent 才整体降级；不可行与超时都必须保留在求解轨迹中。
            fallback = solve_heuristic(problem)
            fallback["status"] = f'{result["status"]}→HEURISTIC'
            fallback["cp_sat_status"] = result["status"]
            result = fallback
        elif result["unscheduled"]:
            # 已有可行解时优先保留 CP-SAT 资源/目标决策，不能把完整解换成另一套启发式结果。
            result["warnings"] = ["CP-SAT 返回部分计划；未排工序保留在 unscheduled，版本不可发布"]

    version = models.ScheduleVersion(
        strategy=strategy,
        solver=result["solver"],
        status="ok",
        time_limit=time_limit,
        solve_seconds=result.get("solve_seconds", 0),
        horizon_start=calendar.start,
        note=note,
        parent_id=parent_id if parent_id is not None else (latest.id if latest else None),
        objective=result.get("objective", {}),
        metrics={"solver_status": result["status"], "solver_fallback": "HEURISTIC" in result["status"]},
    )
    db.add(version)
    db.flush()

    task_map = {t.key: t for t in problem.tasks}
    machine_map = {m.id: m for m in problem.machines.values()}
    operator_map = {o.id: o for o in problem.operators.values()}
    keep = getattr(problem, "status_keep", {})

    original_times = {a.task_key: (a.start, a.end) for a in planning_base.assignments} if planning_base else {}
    for key, a in result["assignments"].items():
        task = task_map.get(key)
        if task is None:
            continue
        extra = keep.get(key, {})
        if key in original_times and (a.get("frozen") or extra.get("status") in ("doing", "done")):
            # 已冻结/已发生的执行记录保留原自然时间；生产坐标只用于未来资源约束。
            start_dt, end_dt = original_times[key]
        else:
            start_dt = calendar.to_datetime(a["start"])
            end_dt = calendar.to_datetime(a["end"])
        db.add(
            models.Assignment(
                version_id=version.id,
                order_id=task.order_id,
                production_no=task.order_code,
                task_key=key,
                seq=task.seq,
                op_name=task.name,
                process_type=task.process_type,
                order_code=task.order_code,
                product_code=task.product_code,
                machine_code=machine_map[a["machine_id"]].code,
                operator_code=operator_map[a["operator_id"]].name,
                machine_id=a["machine_id"],
                operator_id=a["operator_id"],
                start=start_dt,
                end=end_dt,
                quantity=task.quantity,
                priority=task.priority,
                status=extra.get("status", "planned"),
                frozen=bool(a.get("frozen")),
                first_article_minutes=task.first_article_minutes,
                good_qty=extra.get("good_qty", 0),
                scrap_qty=extra.get("scrap_qty", 0),
                actual_start=extra.get("actual_start"),
                actual_end=extra.get("actual_end"),
                actual_minutes=extra.get("actual_minutes", 0),
            )
        )
    db.flush()

    metrics = compute_metrics(problem, result["assignments"])
    if result["assignments"]:
        first_wm = min(a["start"] for a in result["assignments"].values())
        last_wm = max(a["end"] for a in result["assignments"].values())
        plan_start = calendar.to_datetime(first_wm)
        plan_end = calendar.to_datetime(last_wm)
        calendar_hours = (plan_end - plan_start).total_seconds() / 3600
        metrics["kpis"]["plan_start"] = plan_start.isoformat(timespec="minutes")
        metrics["kpis"]["plan_end"] = plan_end.isoformat(timespec="minutes")
        metrics["kpis"]["makespan_calendar_hours"] = round(calendar_hours, 1)
    version.metrics = {
        "kpis": metrics["kpis"],
        "orders": metrics["orders"],
        "tardy_orders": metrics["tardy_orders"],
        "unscheduled": result.get("unscheduled", []),
        "warnings": problem.warnings[:20],
        "strategy_advice": advice,
        "freeze_horizon_minutes": FREEZE_HORIZON_MINUTES if freeze else 0,
        "semi_freeze_days": SEMI_FREEZE_DAYS if freeze else 0,
    }
    version.status = "incomplete" if result.get("unscheduled") else "ok"
    if actor is not None:
        from .ops import add_audit

        add_audit(db, actor, "schedule.draft_created", f"version#{version.id}",
                  {"strategy": strategy, "status": version.status,
                   "unscheduled": len(result.get("unscheduled", []))}, ip)
    db.commit()
    db.refresh(version)
    return serialize_version(version)


def current_version(db: Session) -> models.ScheduleVersion | None:
    from sqlalchemy.orm import selectinload

    return (
        db.query(models.ScheduleVersion)
        .options(selectinload(models.ScheduleVersion.assignments))
        .order_by(models.ScheduleVersion.id.desc())
        .first()
    )


def get_version(db: Session, version_id: int) -> models.ScheduleVersion | None:
    from sqlalchemy.orm import selectinload

    return (
        db.query(models.ScheduleVersion)
        .options(selectinload(models.ScheduleVersion.assignments))
        .filter(models.ScheduleVersion.id == version_id)
        .first()
    )


def execution_version(db: Session) -> models.ScheduleVersion | None:
    """现场唯一执行基线；草稿和待审批版本绝不用于派工/报工。"""
    from .execution import published_version

    return published_version(db)


def serialize_assignment(a: models.Assignment) -> dict:
    return {
        "id": a.id,
        "task_key": a.task_key,
        "production_no": a.production_no,
        "order_code": a.order_code,
        "product_code": a.product_code,
        "seq": a.seq,
        "op_name": a.op_name,
        "process_type": a.process_type,
        "machine_code": a.machine_code,
        "operator_code": a.operator_code,
        "start": a.start.isoformat(timespec="minutes"),
        "end": a.end.isoformat(timespec="minutes"),
        "quantity": a.quantity,
        "priority": a.priority,
        "status": a.status,
        "frozen": a.frozen,
        "good_qty": a.good_qty,
        "scrap_qty": a.scrap_qty,
        "actual_minutes": a.actual_minutes,
        "actual_start": a.actual_start.isoformat(timespec="minutes") if a.actual_start else None,
        "actual_end": a.actual_end.isoformat(timespec="minutes") if a.actual_end else None,
    }


def serialize_version(version: models.ScheduleVersion | None, with_assignments: bool = True) -> dict:
    if version is None:
        return {}
    payload = {
        "id": version.id,
        "created_at": version.created_at.isoformat(timespec="seconds"),
        "strategy": version.strategy,
        "solver": version.solver,
        "status": version.status,
        "solve_seconds": version.solve_seconds,
        "horizon_start": version.horizon_start.isoformat(timespec="minutes"),
        "metrics": version.metrics,
        "objective": version.objective,
        "note": version.note,
        "parent_id": version.parent_id,
    }
    if with_assignments:
        payload["assignments"] = [serialize_assignment(a) for a in sorted(version.assignments, key=lambda x: (x.start, x.machine_code))]
    return payload


def version_diff(db: Session, base_id: int, target_id: int) -> dict:
    base = get_version(db, base_id)
    target = get_version(db, target_id)
    if not base or not target:
        return {}
    base_map = {a.task_key: a for a in base.assignments}
    target_map = {a.task_key: a for a in target.assignments}
    added, removed, changed = [], [], []
    for key, a in target_map.items():
        if key not in base_map:
            added.append(serialize_assignment(a))
            continue
        b = base_map[key]
        if (a.machine_code != b.machine_code or a.operator_code != b.operator_code
                or abs((a.start - b.start).total_seconds()) >= 60):
            changed.append(
                {
                    "task_key": key,
                    "order_code": a.order_code,
                    "op_name": a.op_name,
                    "before": {"machine": b.machine_code, "operator": b.operator_code,
                               "start": b.start.isoformat(timespec="minutes")},
                    "after": {"machine": a.machine_code, "operator": a.operator_code,
                              "start": a.start.isoformat(timespec="minutes")},
                }
            )
    for key, b in base_map.items():
        if key not in target_map:
            removed.append(serialize_assignment(b))
    return {
        "base": base_id, "target": target_id,
        "added": added, "removed": removed, "changed": changed,
        "summary": {"added": len(added), "removed": len(removed), "changed": len(changed),
                    "kept": len(target_map) - len(added) - len(changed)},
    }


def latest_advice(db: Session) -> dict:
    problem, _ = build_problem(db, freeze=False)
    return recommend_strategy(problem)


def progress_summary(db: Session, version: models.ScheduleVersion) -> dict:
    total = len(version.assignments)
    done = sum(1 for a in version.assignments if a.status == "done")
    doing = sum(1 for a in version.assignments if a.status == "doing")
    good = sum(a.good_qty for a in version.assignments)
    scrap = sum(a.scrap_qty for a in version.assignments)
    return {
        "tasks_total": total,
        "tasks_done": done,
        "tasks_doing": doing,
        "progress_rate": round(done / total, 3) if total else 0,
        "good_qty": good,
        "scrap_qty": scrap,
        "scrap_rate": round(scrap / (good + scrap), 3) if good + scrap else 0,
    }
