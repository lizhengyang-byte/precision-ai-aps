"""REST API：主数据、排产、动态重排、报工、AI 助手。"""

from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from .. import excel_io, execution, models, ops, security, services
from ..ai import llm
from ..ai.insight import due_warnings, risk_radar
from ..ai.nlu import parse_instruction
from ..ai.strategy import STRATEGIES
from ..config import DEFAULT_SOLVE_SECONDS
from ..database import get_db
from ..domain import BusinessRuleError
from ..engine.calendar import ShopCalendar
from ..feasibility import feasibility_forecast

router = APIRouter(prefix="/api")


def _order_code(db: Session, code: str) -> models.Order | None:
    return db.query(models.Order).filter(models.Order.code == code.upper()).first()


class OrderIn(BaseModel):
    product_code: str
    qty: int = Field(gt=0)
    due_date: str
    priority: int = Field(default=2, ge=1, le=3)
    customer: str = ""
    note: str = ""


class OrderPatch(BaseModel):
    qty: int | None = None
    due_date: str | None = None
    priority: int | None = None
    customer: str | None = None


class SolveIn(BaseModel):
    strategy: str = "auto"
    time_limit: float = DEFAULT_SOLVE_SECONDS
    note: str = ""
    freeze: bool = True


class EventIn(BaseModel):
    kind: str
    payload: dict = Field(default_factory=dict)
    message: str = ""
    duration_minutes: int | None = None
    auto_reschedule: bool = True


class ReportIn(BaseModel):
    assignment_id: int
    good_qty: int = Field(ge=0)
    scrap_qty: int = Field(default=0, ge=0)
    status: str | None = None
    actual_minutes: int | None = Field(default=None, ge=0)
    actual_start: str | None = None
    actual_end: str | None = None
    operator_name: str = ""
    note: str = ""
    idempotency_key: str | None = Field(default=None, max_length=80)


class ChatIn(BaseModel):
    message: str
    execute: bool = True


def _client(request: Request) -> str:
    return request.client.host if request.client else ""


@router.get("/meta")
def meta():
    return {
        "name": "精密加工 AI 智能排产与进度管控系统",
        "strategies": [
            {"key": k, "label": v["label"], "description": v["desc"]} for k, v in STRATEGIES.items()
        ],
        "capabilities": ["CP-SAT 有限产能排产", "AI 策略推荐", "交付风险雷达", "自然语言调度", "事件驱动重排", "报工与进度看板"],
    }


@router.get("/master")
def master(db: Session = Depends(get_db)):
    machines = [
        {"code": m.code, "name": m.name, "machine_type": m.machine_type,
         "axis_type": m.axis_type, "workshop": m.workshop, "brand": m.brand, "model": m.model,
         "precision_grade": m.precision_grade, "status": m.status, "efficiency": m.efficiency,
         "capabilities": m.capabilities, "travel": m.travel, "accuracy": m.accuracy}
        for m in db.query(models.Machine).order_by(models.Machine.code).all()
    ]
    workers = [
        {"code": w.code, "name": w.name, "level": w.level, "skills": w.skills,
         "workshop": w.workshop, "shift_group": w.shift_group,
         "machines_per_person": w.machines_per_person, "active": w.active}
        for w in db.query(models.Worker).order_by(models.Worker.code).all()
    ]
    products = [
        {"code": p.code, "name": p.name, "material": p.material, "tolerance_um": p.tolerance_um,
         "family": p.family, "drawing_no": p.drawing_no,
         "routings": [
             {"seq": r.seq, "name": r.name, "process_type": r.process_type,
              "std_minutes": r.std_minutes, "setup_minutes": r.setup_minutes,
              "first_article_minutes": r.first_article_minutes,
              "required_level": r.required_level, "machine_type": r.machine_type,
              "min_precision": r.min_precision, "is_outsourced": r.is_outsourced}
             for r in sorted(p.routings, key=lambda x: x.seq)
         ]}
        for p in db.query(models.Product).all()
    ]
    orders = [
        {"id": o.id, "code": o.code, "production_no": o.code,
         "customer_order_no": o.customer_order_no,
         "product_code": o.product.code, "product_name": o.product.name,
         "part_no": o.part_no, "drawing_no": o.drawing_no,
         "qty": o.qty, "due_date": o.due_date.isoformat(timespec="minutes"),
         "planned_due_date": o.planned_due_date.isoformat(timespec="minutes") if o.planned_due_date else None,
         "material_ready_at": o.material_ready_at.isoformat(timespec="minutes") if o.material_ready_at else None,
         "priority": o.priority, "customer": o.customer, "status": o.status,
         "wip_status": o.wip_status,
         "release_at": o.release_at.isoformat(timespec="minutes")}
        for o in db.query(models.Order).filter(models.Order.status != "cancelled").order_by(models.Order.due_date).all()
    ]
    return {"machines": machines, "workers": workers, "products": products, "orders": orders}


@router.post("/orders")
def create_order(payload: OrderIn, request: Request, db: Session = Depends(get_db),
                 user=Depends(security.require_roles("planner", "admin"))):
    product = db.query(models.Product).filter(models.Product.code == payload.product_code).first()
    if not product:
        raise HTTPException(404, "产品不存在")
    code = f"PO{datetime.now().strftime('%Y%m%d')}{db.query(models.Order).count() + 1:03d}"
    order = models.Order(
        code=code, product_id=product.id, qty=payload.qty,
        due_date=datetime.fromisoformat(payload.due_date),
        priority=payload.priority, customer=payload.customer, note=payload.note,
        release_at=datetime.now(), status="open",
    )
    db.add(order)
    ops.add_audit(db, user, "order.created", code, {"qty": order.qty, "due_date": order.due_date.isoformat()},
                  _client(request))
    db.commit()
    return {"code": order.code}


@router.patch("/orders/{code}")
def patch_order(code: str, payload: OrderPatch, request: Request, db: Session = Depends(get_db),
                user=Depends(security.require_roles("planner", "admin"))):
    order = _order_code(db, code)
    if not order:
        raise HTTPException(404, "订单不存在")
    if payload.qty is not None:
        if payload.qty <= 0:
            raise HTTPException(400, "订单数量必须大于 0")
        completed = max((a.good_qty + a.scrap_qty for v in db.query(models.ScheduleVersion)
                         .filter(models.ScheduleVersion.status == "published") for a in v.assignments
                         if a.order_id == order.id), default=0)
        if payload.qty < completed:
            raise HTTPException(409, "新数量不能小于已报工数量，请走订单变更审批")
        order.qty = payload.qty
    if payload.due_date is not None:
        try:
            order.due_date = datetime.fromisoformat(payload.due_date)
        except ValueError as exc:
            raise HTTPException(400, "交期格式无效") from exc
    if payload.priority is not None:
        if payload.priority not in (1, 2, 3):
            raise HTTPException(400, "优先级只能是 1/2/3")
        order.priority = payload.priority
    if payload.customer is not None:
        order.customer = payload.customer
    ops.add_audit(db, user, "order.updated", order.code, payload.model_dump(exclude_none=True), _client(request))
    db.commit()
    return {"code": order.code, "qty": order.qty, "due_date": order.due_date.isoformat(timespec="minutes"),
            "priority": order.priority}


@router.post("/schedule/solve")
def solve(payload: SolveIn, request: Request, db: Session = Depends(get_db),
          user=Depends(security.require_roles("planner", "admin"))):
    if payload.strategy not in ("auto", *STRATEGIES):
        raise HTTPException(400, "未知策略")
    version = services.run_schedule(db, strategy=payload.strategy, time_limit=payload.time_limit,
                                    note=payload.note, freeze=payload.freeze, actor=user, ip=_client(request))
    return version


@router.get("/schedule/current")
def current(db: Session = Depends(get_db)):
    version = services.current_version(db)
    if not version:
        return {"version": {}, "assignments": [], "progress": {}}
    return {
        "version": services.serialize_version(version, with_assignments=False),
        "assignments": [services.serialize_assignment(a) for a in sorted(version.assignments, key=lambda x: (x.machine_code, x.start))],
        "progress": services.progress_summary(db, version),
    }


@router.get("/schedule/versions")
def versions(db: Session = Depends(get_db)):
    rows = db.query(models.ScheduleVersion).order_by(models.ScheduleVersion.id.desc()).limit(30).all()
    return [services.serialize_version(v, with_assignments=False) for v in rows]


@router.get("/schedule/versions/{version_id}")
def version_detail(version_id: int, db: Session = Depends(get_db)):
    version = services.get_version(db, version_id)
    if not version:
        raise HTTPException(404, "版本不存在")
    return services.serialize_version(version)


@router.get("/schedule/diff")
def diff(base: int, target: int, db: Session = Depends(get_db)):
    return services.version_diff(db, base, target)


@router.get("/kpi")
def kpi(db: Session = Depends(get_db)):
    version = services.current_version(db)
    if not version:
        return {}
    return {
        "version": services.serialize_version(version, with_assignments=False),
        "kpis": version.metrics.get("kpis", {}),
        "progress": services.progress_summary(db, version),
        "orders": version.metrics.get("orders", []),
    }


@router.get("/ai/advice")
def advice(db: Session = Depends(get_db)):
    result = services.latest_advice(db)
    version = services.current_version(db)
    if version:
        result["current"] = {
            "strategy": version.strategy,
            "kpis": version.metrics.get("kpis", {}),
        }
    result["llm_enabled"] = llm.available()
    return result


def _current_assignments_wm(version, calendar):
    mapping = {}
    for a in version.assignments:
        start = calendar.to_wm(a.start)
        end = max(start + 1, calendar.to_wm(a.end))
        mapping[a.task_key] = {"machine_id": a.machine_id, "operator_id": a.operator_id,
                               "start": start, "end": end}
    return mapping


@router.get("/ai/radar")
def radar(db: Session = Depends(get_db)):
    version = services.current_version(db)
    if not version:
        return {"risks": [], "bottleneck": [], "skill_gaps": [], "suggestions": ["请先执行一次排产。"]}
    problem, calendar = services.build_problem(db, freeze=False)
    assignments = _current_assignments_wm(version, calendar)
    result = risk_radar(problem, assignments, calendar, {"kpis": version.metrics.get("kpis", {})})
    result["version_id"] = version.id
    return result


@router.post("/ai/chat")
def chat(payload: ChatIn, request: Request, db: Session = Depends(get_db),
         user=Depends(security.require_roles("viewer", "operator", "planner", "admin"))):
    if payload.execute and user.role not in ("planner", "admin"):
        raise HTTPException(403, "自然语言执行仅限计划员或管理员；请改用数智员工的只读/可执行模式")
    if len(payload.message) > 4000:
        raise HTTPException(400, "指令长度不能超过 4000 字")
    orders = db.query(models.Order).all()
    machines = db.query(models.Machine).all()
    workers = db.query(models.Worker).all()
    parsed = parse_instruction(payload.message, orders=orders, machines=machines, workers=workers)

    if parsed["intent"] == "unknown" and llm.available():
        text = llm.narrate({"指标": (services.current_version(db).metrics if services.current_version(db) else {})},
                           payload.message)
        if text:
            return {"reply": text, "action": "llm", "parsed": parsed, "executed": False}

    intent = parsed["intent"]
    entities = parsed["entities"]
    action_detail = ""
    executed = False
    version_payload = None
    diff_payload = None

    def reschedule(note: str):
        nonlocal executed, version_payload, diff_payload
        before = services.current_version(db)
        new_version = services.run_schedule(db, strategy="auto", note=note, freeze=True, actor=user, ip=_client(request))
        executed = True
        version_payload = new_version
        if before:
            diff_payload = services.version_diff(db, before.id, new_version["id"])

    if intent == "query":
        version = services.current_version(db)
        if not version:
            return {"reply": "当前还没有排产版本，先点击“智能排产”。", "parsed": parsed, "executed": False}
        problem, calendar = services.build_problem(db, freeze=False)
        metrics = version.metrics
        radar = risk_radar(problem, _current_assignments_wm(version, calendar), calendar,
                           {"kpis": metrics.get("kpis", {})})
        high = [r for r in radar["risks"] if r["level"] == "高"]
        lines = [f"当前版本 #{version.id}：{metrics['kpis']['orders_late']} 张订单存在拖期风险。"]
        if high:
            lines.append("高风险：" + "；".join(f"{r['order_code']}（{r['reason']}）" for r in high[:3]))
        lines.append("瓶颈：" + "；".join(f"{b['code']} 利用率 {b['utilization']:.0%}" for b in radar["bottleneck"][:2]))
        return {"reply": "\n".join(lines), "parsed": parsed, "executed": False,
                "radar": radar}

    if not payload.execute:
        return {"reply": "已解析：" + parsed["explanation"] + "（仅解析，未执行）",
                "parsed": parsed, "executed": False}

    def change_order(target, *, qty=None, priority=None, due_date=None):
        if target is None:
            raise HTTPException(404, "订单不存在")
        if qty is not None and qty <= 0:
            raise HTTPException(400, "订单数量必须大于 0")
        if due_date:
            try:
                datetime.fromisoformat(due_date)
            except ValueError as exc:
                raise HTTPException(400, "交期格式无效") from exc
        baseline = execution.published_version(db)
        completed = max((a.good_qty + a.scrap_qty for a in (baseline.assignments if baseline else [])
                         if a.order_id == target.id), default=0)
        if qty is not None and qty < completed:
            raise HTTPException(409, "新数量不能小于已报工数量，请走订单变更审批")
        try:
            if qty is not None:
                target.qty = qty
            if priority is not None:
                target.priority = priority
            if due_date:
                target.due_date = datetime.fromisoformat(due_date)
            ops.add_audit(db, user, "order.updated_by_nlp", target.code,
                          {"qty": qty, "priority": priority, "due_date": due_date}, _client(request))
            db.commit()
        except Exception:
            db.rollback()
            raise
        return reschedule(f"自然语言订单变更 {target.code}")

    if intent == "reschedule":
        reschedule("自然语言指令：滚动重排")
        action_detail = "已执行滚动重排（冻结已开工工序）"

    elif intent == "urgent":
        codes = entities.get("order_codes") or []
        target = _order_code(db, codes[0]) if codes else None
        if target:
            change_order(target, priority=3, due_date=entities.get("deadline"))
            action_detail = f"订单 {target.code} 已设为加急" + (f"，交期 {target.due_date:%m-%d %H:%M}" if entities.get("deadline") else "")
        else:
            return {"reply": "没有识别到具体订单号，请补充（例如 PO20261127001）。", "parsed": parsed, "executed": False}

    elif intent == "breakdown":
        code = (entities.get("machine_codes") or [None])[0]
        minutes = entities.get("duration_minutes") or 240
        if not code:
            return {"reply": "请指明故障设备（如 CNC-M03 或“五轴”）。", "parsed": parsed, "executed": False}
        try:
            event = services.create_event(db, kind="breakdown", payload={"machine_code": code},
                                         message=f"{code} 故障停机 {minutes} 分钟",
                                         duration_minutes=minutes, actor=user, ip=_client(request))
        except BusinessRuleError as exc:
            raise HTTPException(exc.status_code, str(exc)) from exc
        action_detail = f"已登记 {event.id} 号事件：{code} 停机 {minutes} 分钟"
        reschedule(f"设备故障 {code} 停机 {minutes} 分钟")

    elif intent == "leave":
        name = (entities.get("worker_names") or [None])[0]
        minutes = entities.get("duration_minutes") or 480
        if not name:
            return {"reply": "请指明请假人员姓名。", "parsed": parsed, "executed": False}
        try:
            event = services.create_event(db, kind="leave", payload={"worker_name": name},
                                         message=f"{name} 请假 {minutes} 分钟",
                                         duration_minutes=minutes, actor=user, ip=_client(request))
        except BusinessRuleError as exc:
            raise HTTPException(exc.status_code, str(exc)) from exc
        action_detail = f"已登记 {event.id} 号事件：{name} 缺勤 {minutes} 分钟"
        reschedule(f"人员缺勤 {name}")

    elif intent == "quantity":
        codes = entities.get("order_codes") or []
        target = _order_code(db, codes[0]) if codes else None
        qty = entities.get("quantity")
        if not target or not qty:
            return {"reply": "需要同时给出订单号与新的数量。", "parsed": parsed, "executed": False}
        change_order(target, qty=qty)
        action_detail = f"订单 {target.code} 数量改为 {qty}"
    else:
        return {"reply": parsed["explanation"], "parsed": parsed, "executed": False}

    reply = action_detail
    if version_payload:
        k = version_payload["metrics"]["kpis"]
        reply += f"\n重排完成（版本 #{version_payload['id']}，{version_payload['solver']}）：按期率 {k['on_time_rate']:.0%}，拖期 {k['orders_late']} 单，完工跨度 {k['makespan_hours']} 小时。"
        if diff_payload:
            reply += f"\n影响：{diff_payload['summary']['changed']} 道工序时间/资源发生变化，{diff_payload['summary']['removed']} 道移出，{diff_payload['summary']['added']} 道新增。"
    return {"reply": reply, "parsed": parsed, "executed": executed,
            "version": version_payload, "diff": diff_payload}


@router.get("/feasibility")
def feasibility(db: Session = Depends(get_db)):
    """第 1 级：交期可行性测算（无限产能，秒级）。"""
    return feasibility_forecast(db)


@router.get("/warnings")
def warnings(db: Session = Depends(get_db)):
    """三级交期预警（红/黄/橙）。"""
    return due_warnings(db)


@router.get("/excel/export")
def excel_export(db: Session = Depends(get_db)):
    content = excel_io.export_orders(db)
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=orders.xlsx"},
    )


@router.post("/excel/import")
async def excel_import(file: UploadFile, request: Request, db: Session = Depends(get_db),
                       user=Depends(security.require_roles("planner", "admin"))):
    content = await file.read()
    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(413, "Excel 文件不能超过 20MB")
    try:
        result = excel_io.import_orders(db, content, file.filename or "")
        ops.add_audit(db, user, "excel.imported", file.filename or "",
                      {"imported": result.get("imported", 0), "errors": result.get("errors", [])}, _client(request))
        db.commit()
    except Exception:
        db.rollback()
        raise
    return result


@router.post("/events")
def create_event(payload: EventIn, request: Request, db: Session = Depends(get_db),
                 user=Depends(security.require_roles("operator", "planner", "admin"))):
    if payload.kind not in ("breakdown", "leave", "maintenance", "insert", "quantity", "outsource"):
        raise HTTPException(400, "未知事件类型")
    if payload.duration_minutes is not None and payload.duration_minutes <= 0:
        raise HTTPException(400, "持续分钟必须大于 0")
    if payload.auto_reschedule and user.role == "operator":
        raise HTTPException(403, "操作工可登记异常，但自动重排需计划员执行")
    try:
        event = services.create_event(db, kind=payload.kind, payload=payload.payload, message=payload.message,
                                     duration_minutes=payload.duration_minutes, actor=user, ip=_client(request))
    except BusinessRuleError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc
    result = {"event_id": event.id, "kind": event.kind, "message": event.message}
    if payload.auto_reschedule:
        result["version"] = services.run_schedule(db, strategy="auto",
                                                 note=f"事件驱动重排：{payload.message or payload.kind}", actor=user)
    return result


@router.post("/progress/report")
def report(payload: ReportIn, request: Request, db: Session = Depends(get_db),
           user=Depends(security.require_roles("operator", "planner", "admin"))):
    try:
        result = execution.report_progress(db, actor=user, **payload.model_dump())
    except BusinessRuleError as exc:
        db.rollback()
        raise HTTPException(exc.status_code, str(exc)) from exc
    return result


@router.post("/orders/{code}/receive")
def receive_order(code: str, request: Request, db: Session = Depends(get_db),
                  user=Depends(security.require_roles("operator", "planner", "admin"))):
    try:
        result = execution.transition_order(db, code, "receive", actor=user)
    except BusinessRuleError as exc:
        db.rollback()
        raise HTTPException(exc.status_code, str(exc)) from exc
    return result


@router.post("/orders/{code}/deliver")
def deliver_order(code: str, request: Request, db: Session = Depends(get_db),
                  user=Depends(security.require_roles("planner", "admin"))):
    try:
        result = execution.transition_order(db, code, "deliver", actor=user)
    except BusinessRuleError as exc:
        db.rollback()
        raise HTTPException(exc.status_code, str(exc)) from exc
    return result


@router.get("/orders/{code}/trace")
def trace_order(code: str, db: Session = Depends(get_db)):
    try:
        return execution.order_trace(db, code)
    except BusinessRuleError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc
