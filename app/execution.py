"""生产执行领域服务：发布基线、顺序报工、完工入库与交付。

HTTP、内置智能体与 opencode/MCP 都必须走这里，不能各自拼写业务规则。
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime

from sqlalchemy import and_, case, exists, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import models, services
from .domain import BusinessRuleError


def published_version(db: Session) -> models.ScheduleVersion | None:
    from sqlalchemy.orm import selectinload

    return (
        db.query(models.ScheduleVersion)
        .options(selectinload(models.ScheduleVersion.assignments))
        .filter(models.ScheduleVersion.status == "published")
        .order_by(models.ScheduleVersion.id.desc())
        .first()
    )


def _progress_guard(db: Session, assignment_id: int) -> None:
    """一次 SQL 校验发布基线与工艺顺序，避免读取过期的 ORM 关系集合。"""
    previous = models.Assignment.__table__.alias("previous")
    guard = db.execute(
        select(
            models.Assignment.id,
            models.Assignment.status,
            func.count(previous.c.id),
        ).select_from(models.Assignment).join(
            models.ScheduleVersion,
            (models.ScheduleVersion.id == models.Assignment.version_id)
            & (models.ScheduleVersion.status == "published"),
        ).outerjoin(
            previous,
            (previous.c.order_id == models.Assignment.order_id)
            & (previous.c.version_id == models.ScheduleVersion.id)
            & (previous.c.seq < models.Assignment.seq)
            & (previous.c.status != "done"),
        ).where(models.Assignment.id == assignment_id).group_by(models.Assignment.id)
    ).first()
    if guard is None:
        raise BusinessRuleError("工序任务不属于当前已发布计划，不能报工", 409)
    if guard[1] == "done":
        raise BusinessRuleError("该工序已完工，不能重复报工；如需纠错请走报工冲销流程")
    if guard[2]:
        raise BusinessRuleError("前道工序尚未完工，不能跳序报工")


def _report_result(db: Session, assignment_id: int, replay: bool = False) -> dict:
    assignment = db.get(models.Assignment, assignment_id)
    order = db.get(models.Order, assignment.order_id) if assignment and assignment.order_id else None
    baseline = published_version(db)
    return {
        "assignment": services.serialize_assignment(assignment),
        "order": serialize_order(order) if order else None,
        "progress": services.progress_summary(db, baseline) if baseline else {},
        "idempotent_replay": replay,
    }


def _atomic_progress_update(db: Session, assignment_id: int, good: int, scrap: int,
                            minutes: int, status: str | None, started: datetime | None,
                            ended: datetime | None, now: datetime) -> None:
    """数据库内比较并增加累计数量；没有行锁的 SQLite 也不会因先查后写超报。"""
    assignment = models.Assignment
    total = assignment.good_qty + assignment.scrap_qty + good + scrap
    finished = total == assignment.quantity
    finished = finished | (status == "done")
    previous = models.Assignment.__table__.alias("atomic_previous")
    on_baseline = select(models.ScheduleVersion.id).where(and_(
        models.ScheduleVersion.id == models.Assignment.version_id,
        models.ScheduleVersion.status == "published",
    )).scalar_subquery()
    unfinished_previous = select(previous.c.id).where(and_(
        previous.c.order_id == models.Assignment.order_id,
        previous.c.version_id == models.Assignment.version_id,
        previous.c.seq < models.Assignment.seq,
        previous.c.status != "done",
    ))
    # 相关子查询与 UPDATE 使用同一行，不引入另一份 assignments 表造成笛卡尔积。
    valid_execution = and_(exists(on_baseline), ~exists(unfinished_previous))
    result = db.execute(
        update(assignment)
        .where(
            assignment.id == assignment_id,
            assignment.status != "done",
            total <= assignment.quantity,
            valid_execution,
        )
        .values(
            good_qty=assignment.good_qty + good,
            scrap_qty=assignment.scrap_qty + scrap,
            actual_minutes=assignment.actual_minutes + minutes,
            actual_start=func.coalesce(started, assignment.actual_start, now),
            actual_end=ended or case(
                (finished, now), else_=None
            ),
            reported_at=now,
            status=case((finished, "done"), else_="doing"),
        )
    )
    if result.rowcount == 1:
        return
    db.rollback()
    _progress_guard(db, assignment_id)
    raise BusinessRuleError("累计报工数量超过该工序计划数量，或任务已被其他请求完工", 409)


def execution_version(db: Session) -> models.ScheduleVersion:
    version = published_version(db)
    if version is None:
        raise BusinessRuleError("尚无已发布计划；请先提交、审批并发布排产版本")
    return version


def serialize_order(order: models.Order) -> dict:
    return {
        "id": order.id,
        "code": order.code,
        "production_no": order.code,
        "customer_order_no": order.customer_order_no,
        "product_code": order.product.code,
        "product_name": order.product.name,
        "part_no": order.part_no,
        "drawing_no": order.drawing_no,
        "qty": order.qty,
        "due_date": order.due_date.isoformat(timespec="minutes"),
        "planned_due_date": order.planned_due_date.isoformat(timespec="minutes") if order.planned_due_date else None,
        "material_ready_at": (
            order.material_ready_at.isoformat(timespec="minutes") if order.material_ready_at else None
        ),
        "release_at": order.release_at.isoformat(timespec="minutes"),
        "priority": order.priority,
        "customer": order.customer,
        "status": order.status,
        "wip_status": order.wip_status,
        "completed_at": order.completed_at.isoformat(timespec="seconds") if order.completed_at else None,
        "delivered_at": order.delivered_at.isoformat(timespec="seconds") if order.delivered_at else None,
    }


def refresh_order_state(db: Session, order: models.Order) -> None:
    """从执行基线的工序结果推导订单状态，不用一次报工武断改写整单。"""
    version = published_version(db)
    if version is None:
        return
    items = sorted(
        (a for a in version.assignments if a.order_id == order.id),
        key=lambda a: a.seq,
    )
    if not items:
        return
    # 已交付是不可逆终态；已入库只能在对应执行基线内回读，不能因历史草稿重排而倒退。
    if order.wip_status == "已交付":
        order.status = "done"
        return
    if order.wip_status == "已入库":
        order.status = "done"
        return
    doing = next((a for a in items if a.status == "doing"), None)
    if doing:
        order.status = "scheduled"
        order.wip_status = "加工中"
        return
    if any(a.status != "done" for a in items):
        order.status = "scheduled"
        if order.wip_status not in ("待料", "待资料", "暂停", "外协", "热处理"):
            order.wip_status = "待加工"
        return
    last = items[-1]
    if last.process_type == "inspect":
        order.status = "done"
        order.wip_status = "待入库"
        order.completed_at = order.completed_at or last.actual_end or last.reported_at or datetime.now()
    else:
        order.status = "scheduled"
        order.wip_status = "待检"


def report_progress(
    db: Session,
    *,
    assignment_id: int,
    good_qty: int = 0,
    scrap_qty: int = 0,
    status: str | None = None,
    actual_minutes: int | None = None,
    actual_start: str | datetime | None = None,
    actual_end: str | datetime | None = None,
    operator_name: str = "",
    note: str = "",
    reported_at: datetime | None = None,
    idempotency_key: str | None = None,
    actor: str = "",
) -> dict:
    """追加一次报工并推进订单；支持幂等重试，数量由 SQL 原子更新保护。"""
    from .ops import add_audit

    if good_qty < 0 or scrap_qty < 0 or good_qty + scrap_qty <= 0:
        raise BusinessRuleError("本次良品与报废数量合计必须大于 0，且不能为负数", 400)
    if actual_minutes is not None and actual_minutes < 0:
        raise BusinessRuleError("实际工时不能为负数", 400)
    if status is not None and status not in ("doing", "done"):
        raise BusinessRuleError("报工状态只能是 doing 或 done；planned 由未报工表示", 400)
    request_hash = hashlib.sha256(json.dumps(
        [assignment_id, good_qty, scrap_qty, status, actual_minutes,
         str(actual_start or ""), str(actual_end or ""), operator_name, note],
        ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()
    if idempotency_key is not None:
        idempotency_key = idempotency_key.strip()
        if not idempotency_key or len(idempotency_key) > 80:
            raise BusinessRuleError("报工幂等键应为 1—80 个字符", 400)
    else:
        # 无客户端幂等键时保留历史追加语义；业务终端必须提供幂等键来防双击。
        idempotency_key = None
    existing = None
    if idempotency_key is not None:
        existing = db.query(models.ProgressReport).filter(
            models.ProgressReport.assignment_id == assignment_id,
            models.ProgressReport.idempotency_key == idempotency_key,
        ).first()
    if existing:
        if existing.request_hash and existing.request_hash != request_hash:
            raise BusinessRuleError("同一幂等键不能用于不同的报工内容", 409)
        return _report_result(db, assignment_id, replay=True)

    _progress_guard(db, assignment_id)
    assignment = db.get(models.Assignment, assignment_id)
    order = db.get(models.Order, assignment.order_id) if assignment.order_id else None
    if order is not None and order.wip_status in ("已入库", "已交付"):
        raise BusinessRuleError("已入库或已交付订单不能直接回写普通报工，需走冲销与返工流程", 409)
    if good_qty + scrap_qty > assignment.quantity:
        raise BusinessRuleError("本次报工数量超过该工序计划数量", 400)
    if status == "done" and assignment.good_qty + assignment.scrap_qty + good_qty + scrap_qty < assignment.quantity:
        raise BusinessRuleError("未报满计划数量，不能标记完工；短装/报废关闭需单独审批")

    now = reported_at or datetime.now()

    def parse_dt(value: str | datetime | None) -> datetime | None:
        if value is None or isinstance(value, datetime):
            return value
        try:
            return datetime.fromisoformat(value)
        except ValueError as exc:
            raise BusinessRuleError("实际时间格式无效，应为 ISO 日期时间", 400) from exc

    try:
        started = parse_dt(actual_start)
        ended = parse_dt(actual_end)
        if started and ended and ended < started:
            raise BusinessRuleError("实际完工时间不能早于实际开工时间", 400)
        if started and ended and actual_minutes is not None:
            elapsed = max(0, int((ended - started).total_seconds() // 60))
            if actual_minutes > elapsed:
                raise BusinessRuleError("实际工时不能超过本次实际起止时间的跨度", 400)

        _atomic_progress_update(db, assignment_id, good_qty, scrap_qty, int(actual_minutes or 0),
                                status, started, ended, now)
        # UPDATE 只改本工序累计值，不能把 ORM 快照当作新增数量读回。
        db.expire(assignment)
        db.add(
            models.ProgressReport(
                assignment_id=assignment.id,
                idempotency_key=idempotency_key,
                production_no=assignment.production_no,
                good_qty=good_qty,
                scrap_qty=scrap_qty,
                actual_minutes=int(actual_minutes or 0),
                operator_name=operator_name or assignment.operator_code,
                note=note,
                request_hash=request_hash,
                reported_at=now,
            )
        )
        if assignment.order_id:
            order = db.get(models.Order, assignment.order_id)
            if order:
                refresh_order_state(db, order)
        add_audit(db, actor, "progress.reported", f"assignment#{assignment_id}",
                  {"good_qty": good_qty, "scrap_qty": scrap_qty, "actual_minutes": actual_minutes,
                   "status": status, "idempotency_key": idempotency_key})
        db.commit()
    except IntegrityError:
        # 同一幂等键的并发重试只允许一条流水；第二个请求返回已落地结果。
        db.rollback()
        existing = db.query(models.ProgressReport).filter(
            models.ProgressReport.assignment_id == assignment_id,
            models.ProgressReport.idempotency_key == idempotency_key,
        ).first()
        if existing:
            if existing.request_hash and existing.request_hash != request_hash:
                raise BusinessRuleError("同一幂等键不能用于不同的报工内容", 409)
            return _report_result(db, assignment_id, replay=True)
        raise
    except Exception:
        db.rollback()
        raise
    return _report_result(db, assignment_id)


def transition_order(db: Session, code: str, action: str, actor=None) -> dict:
    from .ops import add_audit

    order = db.query(models.Order).filter(models.Order.code == code.upper()).first()
    if order is None:
        raise BusinessRuleError("订单不存在", 404)
    try:
        if order.wip_status == "已入库" and action == "receive":
            return serialize_order(order)
        if order.wip_status == "已交付" and action == "deliver":
            return serialize_order(order)
        if action == "receive":
            if order.status != "done" or order.wip_status != "待入库":
                raise BusinessRuleError("订单尚未完成最终检验，不能入库")
            order.wip_status = "已入库"
        elif action == "deliver":
            if order.wip_status != "已入库":
                raise BusinessRuleError("订单尚未入库，不能交付")
            order.wip_status = "已交付"
            order.delivered_at = datetime.now()
        else:
            raise BusinessRuleError("未知订单动作", 400)
        add_audit(db, actor, f"order.{action}d" if action == "deliver" else "order.received",
                  code.upper(), {})
        db.commit()
    except Exception:
        db.rollback()
        raise
    return serialize_order(order)


def order_trace(db: Session, code: str) -> dict:
    order = db.query(models.Order).filter(models.Order.code == code.upper()).first()
    if order is None:
        raise BusinessRuleError("订单不存在", 404)
    version = published_version(db)
    items = sorted(
        (a for a in (version.assignments if version else []) if a.order_id == order.id),
        key=lambda a: a.seq,
    )
    ids = [a.id for a in items]
    reports = (
        db.query(models.ProgressReport)
        .filter(models.ProgressReport.assignment_id.in_(ids))
        .order_by(models.ProgressReport.id)
        .all()
        if ids else []
    )
    documents = (
        db.query(models.ProductionDocument)
        .join(models.DocumentLink, models.DocumentLink.document_id == models.ProductionDocument.id)
        .filter(
            models.DocumentLink.entity_type == "order",
            models.DocumentLink.entity_code == order.code,
            models.ProductionDocument.status == "approved",
        )
        .order_by(models.ProductionDocument.path, models.ProductionDocument.revision.desc())
        .all()
    )
    return {
        "order": serialize_order(order),
        "execution_version_id": version.id if version else None,
        "operations": [services.serialize_assignment(a) for a in items],
        "reports": [
            {
                "id": r.id,
                "assignment_id": r.assignment_id,
                "good_qty": r.good_qty,
                "scrap_qty": r.scrap_qty,
                "actual_minutes": r.actual_minutes,
                "operator_name": r.operator_name,
                "note": r.note,
                "reported_at": r.reported_at.isoformat(timespec="seconds"),
            }
            for r in reports
        ],
        "documents": [
            {"id": d.id, "path": d.path, "revision": d.revision, "title": d.title} for d in documents
        ],
    }
