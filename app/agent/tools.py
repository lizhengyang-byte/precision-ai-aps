"""工具注册表：把排产系统能力封装为「数智员工」可调用的工具（单一事实源）。

同一注册表同时服务：本地智能体循环（loop.py）、MCP 桥接（mcp_server.py）、
CLI（cli.py）与 HTTP API（api/agent.py），保证工具名与参数 schema 一致。
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Callable

from sqlalchemy.orm import Session

from .. import models, ops, services
from ..ai.config_store import tool_enabled
from ..ai.insight import due_warnings, risk_radar
from ..feasibility import feasibility_forecast
from .skills import create_skill, delete_skill, list_skills
from .skills import serialize as serialize_skill


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict
    fn: Callable[[Session, dict], Any]
    category: str = "排产"
    read_only: bool = True

    def schema(self) -> dict:
        return {
            "type": "function",
            "function": {"name": self.name, "description": self.description, "parameters": self.parameters},
        }

    def enabled(self) -> bool:
        return tool_enabled(self.name)


# ---------------------------------------------------------------- 工具实现

def _solve(db: Session, p: dict) -> dict:
    return services.run_schedule(
        db,
        strategy=p.get("strategy", "auto"),
        time_limit=float(p.get("time_limit", 20)),
        note=p.get("note", ""),
        freeze=bool(p.get("freeze", True)),
    )


def _master(db: Session, p: dict) -> dict:
    machines = [
        {"code": m.code, "name": m.name, "machine_type": m.machine_type,
         "axis_type": m.axis_type, "workshop": m.workshop, "brand": m.brand, "model": m.model,
         "precision_grade": m.precision_grade, "status": m.status, "efficiency": m.efficiency,
         "capabilities": m.capabilities}
        for m in db.query(models.Machine).order_by(models.Machine.code).all()
    ]
    workers = [
        {"code": w.code, "name": w.name, "level": w.level, "skills": w.skills,
         "workshop": w.workshop, "shift_group": w.shift_group,
         "machines_per_person": w.machines_per_person, "active": w.active}
        for w in db.query(models.Worker).order_by(models.Worker.code).all()
    ]
    products = [
        {"code": prod.code, "name": prod.name, "material": prod.material,
         "tolerance_um": prod.tolerance_um, "family": prod.family, "drawing_no": prod.drawing_no,
         "routings": [
             {"seq": r.seq, "name": r.name, "process_type": r.process_type,
              "std_minutes": r.std_minutes, "setup_minutes": r.setup_minutes,
              "first_article_minutes": r.first_article_minutes, "required_level": r.required_level,
              "machine_type": r.machine_type, "min_precision": r.min_precision, "is_outsourced": r.is_outsourced}
             for r in sorted(prod.routings, key=lambda x: x.seq)
         ]}
        for prod in db.query(models.Product).all()
    ]
    orders = [
        {"id": o.id, "code": o.code, "customer_order_no": o.customer_order_no,
         "product_code": o.product.code, "product_name": o.product.name,
         "part_no": o.part_no, "drawing_no": o.drawing_no, "qty": o.qty,
         "due_date": o.due_date.isoformat(timespec="minutes"),
         "planned_due_date": o.planned_due_date.isoformat(timespec="minutes") if o.planned_due_date else None,
         "material_ready_at": o.material_ready_at.isoformat(timespec="minutes") if o.material_ready_at else None,
         "priority": o.priority, "customer": o.customer, "status": o.status, "wip_status": o.wip_status}
        for o in db.query(models.Order).filter(models.Order.status != "cancelled").order_by(models.Order.due_date).all()
    ]
    return {"machines": machines, "workers": workers, "products": products, "orders": orders}


def _feasibility(db: Session, p: dict) -> dict:
    return feasibility_forecast(db)


def _warnings(db: Session, p: dict) -> dict:
    return due_warnings(db)


def _radar(db: Session, p: dict) -> dict:
    version = services.current_version(db)
    if not version:
        return {"risks": [], "suggestions": ["请先执行一次排产。"]}
    problem, calendar = services.build_problem(db, freeze=False)
    assignments = {
        a.task_key: {
            "machine_id": a.machine_id, "operator_id": a.operator_id,
            "start": calendar.to_wm(a.start),
            "end": max(calendar.to_wm(a.start) + 1, calendar.to_wm(a.end)),
        }
        for a in version.assignments
    }
    result = risk_radar(problem, assignments, calendar, {"kpis": version.metrics.get("kpis", {})})
    result["version_id"] = version.id
    return result


def _kpi(db: Session, p: dict) -> dict:
    version = services.current_version(db)
    if not version:
        return {}
    return {
        "version": services.serialize_version(version, with_assignments=False),
        "kpis": version.metrics.get("kpis", {}),
        "progress": services.progress_summary(db, version),
        "orders": version.metrics.get("orders", []),
    }


def _current(db: Session, p: dict) -> dict:
    version = services.current_version(db)
    if not version:
        return {"version": {}, "assignments": [], "progress": {}}
    return {
        "version": services.serialize_version(version, with_assignments=False),
        "assignments": [services.serialize_assignment(a)
                        for a in sorted(version.assignments, key=lambda x: (x.machine_code, x.start))],
        "progress": services.progress_summary(db, version),
    }


def _versions(db: Session, p: dict) -> dict:
    rows = db.query(models.ScheduleVersion).order_by(models.ScheduleVersion.id.desc()).limit(30).all()
    return {"versions": [services.serialize_version(v, with_assignments=False) for v in rows]}


def _diff(db: Session, p: dict) -> dict:
    return services.version_diff(db, int(p["base"]), int(p["target"]))


def _report(db: Session, p: dict) -> dict:
    assignment = db.query(models.Assignment).filter(models.Assignment.id == int(p["assignment_id"])).first()
    if not assignment:
        return {"error": "工序任务不存在"}
    good = int(p.get("good_qty", 0))
    scrap = int(p.get("scrap_qty", 0))
    assignment.good_qty += good
    assignment.scrap_qty += scrap
    if p.get("actual_minutes") is not None:
        assignment.actual_minutes = int(p["actual_minutes"])
    assignment.reported_at = datetime.now()
    if p.get("status") in ("planned", "doing", "done"):
        assignment.status = p["status"]
    elif assignment.good_qty >= assignment.quantity and assignment.quantity > 0:
        assignment.status = "done"
    elif assignment.good_qty > 0:
        assignment.status = "doing"
    db.add(models.ProgressReport(assignment_id=assignment.id, production_no=assignment.production_no,
                                 good_qty=good, scrap_qty=scrap,
                                 actual_minutes=int(p.get("actual_minutes", 0) or 0),
                                 operator_name=p.get("operator_name", "") or assignment.operator_code,
                                 note=p.get("note", "")))
    if assignment.order_id:
        order = db.get(models.Order, assignment.order_id)
        if order and assignment.status == "done" and assignment.process_type != "inspect":
            order.wip_status = "待检"
    db.commit()
    version = services.get_version(db, assignment.version_id)
    return {"assignment": services.serialize_assignment(assignment),
            "progress": services.progress_summary(db, version)}


def _event(db: Session, p: dict) -> dict:
    kind = p.get("kind", "maintenance")
    now = datetime.now()
    end = now + timedelta(minutes=int(p["duration_minutes"])) if p.get("duration_minutes") else None
    payload = {}
    if p.get("machine_code"):
        payload["machine_code"] = p["machine_code"]
    if p.get("worker_name"):
        payload["worker_name"] = p["worker_name"]
    event = models.EventLog(kind=kind, payload=payload, message=p.get("message", ""),
                            start=now, end=end, active=True)
    db.add(event)
    db.commit()
    result = {"event_id": event.id, "kind": event.kind, "message": event.message}
    if p.get("auto_reschedule", True):
        result["version"] = services.run_schedule(db, strategy="auto", note=f"事件驱动重排：{event.message or kind}")
    return result


def _capacity(db: Session, p: dict) -> dict:
    return ops.capacity_forecast(db, int(p.get("days", 7)))


def _oee(db: Session, p: dict) -> dict:
    return ops.oee(db)


def _dispatch(db: Session, p: dict) -> dict:
    return ops.dispatch(db, p.get("day"))


def _advice(db: Session, p: dict) -> dict:
    return services.latest_advice(db)


# ---------------------------------------------------------------- 技能库工具

def _skill_create(db: Session, p: dict) -> dict:
    """自主新建/更新技能：把可复用方法沉淀进技能库。"""
    skill, err = create_skill(
        db,
        name=str(p.get("name") or ""),
        title=str(p.get("title") or ""),
        description=str(p.get("description") or ""),
        instructions=str(p.get("instructions") or ""),
        category=str(p.get("category") or "通用"),
        source="created",
        created_by="agent",
    )
    if err:
        return {"error": err}
    return {"skill": serialize_skill(skill)}


def _skill_list(db: Session, p: dict) -> dict:
    category = p.get("category") or None
    rows = list_skills(db, category=category)
    return {"skills": [serialize_skill(s) for s in rows]}


def _skill_delete(db: Session, p: dict) -> dict:
    ident = p.get("name") or p.get("id")
    if ident is None or (isinstance(ident, str) and not ident.strip()):
        return {"error": "缺少技能 name 或 id"}
    if not delete_skill(db, ident):
        return {"error": "技能不存在"}
    return {"deleted": True}


# ---------------------------------------------------------------- 注册表

_SCHEMAS: dict[str, dict] = {
    "solve_schedule": {
        "type": "object",
        "properties": {
            "strategy": {"type": "string", "enum": ["auto", "balanced", "due_date", "efficiency", "changeover"],
                         "description": "排产策略，auto 表示自动推荐"},
            "time_limit": {"type": "number", "description": "求解时间上限（秒），默认 20"},
            "note": {"type": "string", "description": "本次排产备注"},
            "freeze": {"type": "boolean", "description": "是否冻结已开工/临近工序，默认 true"},
        },
    },
    "get_master_data": {"type": "object", "properties": {}},
    "get_feasibility": {"type": "object", "properties": {}},
    "get_warnings": {"type": "object", "properties": {}},
    "get_risk_radar": {"type": "object", "properties": {}},
    "get_kpi": {"type": "object", "properties": {}},
    "get_current_schedule": {"type": "object", "properties": {}},
    "get_versions": {"type": "object", "properties": {}},
    "diff_versions": {
        "type": "object",
        "properties": {
            "base": {"type": "integer", "description": "基准版本号"},
            "target": {"type": "integer", "description": "目标版本号"},
        },
        "required": ["base", "target"],
    },
    "report_progress": {
        "type": "object",
        "properties": {
            "assignment_id": {"type": "integer", "description": "工序任务 ID"},
            "good_qty": {"type": "integer", "description": "良品数量"},
            "scrap_qty": {"type": "integer", "description": "报废数量"},
            "actual_minutes": {"type": "integer", "description": "实际加工工时（分钟）"},
            "status": {"type": "string", "enum": ["planned", "doing", "done"], "description": "报工后状态"},
            "operator_name": {"type": "string", "description": "报工人员姓名"},
            "note": {"type": "string", "description": "备注"},
        },
        "required": ["assignment_id", "good_qty"],
    },
    "register_event": {
        "type": "object",
        "properties": {
            "kind": {"type": "string", "enum": ["breakdown", "leave", "maintenance", "insert", "quantity", "outsource"],
                     "description": "事件类型：设备故障/人员缺勤/保养/插单/批量变更/外协"},
            "message": {"type": "string", "description": "事件描述"},
            "duration_minutes": {"type": "integer", "description": "持续分钟数"},
            "machine_code": {"type": "string", "description": "涉及设备编号（故障/保养用）"},
            "worker_name": {"type": "string", "description": "涉及人员姓名（缺勤用）"},
            "auto_reschedule": {"type": "boolean", "description": "是否登记后自动重排，默认 true"},
        },
        "required": ["kind"],
    },
    "get_capacity": {
        "type": "object",
        "properties": {"days": {"type": "integer", "description": "未来天数，默认 7"}},
    },
    "get_oee": {"type": "object", "properties": {}},
    "get_dispatch": {
        "type": "object",
        "properties": {"day": {"type": "string", "description": "派工日期（YYYY-MM-DD），默认今天"}},
    },
    "get_strategy_advice": {"type": "object", "properties": {}},
    "create_skill": {
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "技能标识（唯一 slug，英文/拼音，如 weekly-warning-report）"},
            "title": {"type": "string", "description": "技能展示名（中文）"},
            "description": {"type": "string", "description": "一句话说明何时用、做什么"},
            "instructions": {"type": "string", "description": "执行指引：具体步骤/方法/输出格式"},
            "category": {"type": "string", "description": "分类，如 排产/预警/报表，默认「通用」"},
        },
        "required": ["name", "instructions"],
    },
    "list_skills": {
        "type": "object",
        "properties": {"category": {"type": "string", "description": "按分类筛选（可选）"}},
    },
    "delete_skill": {
        "type": "object",
        "properties": {"name": {"type": "string", "description": "要删除的技能 name（标识）或 id"}},
        "required": ["name"],
    },
}

TOOLS: list[Tool] = [
    Tool("solve_schedule", "执行一次有限产能排产（可选策略，返回新版本号、按期率、拖期等）。", _SCHEMAS["solve_schedule"], _solve, category="排产", read_only=False),
    Tool("get_master_data", "查询主数据：设备/人员/产品/工艺/订单台账。", _SCHEMAS["get_master_data"], _master, category="主数据"),
    Tool("get_feasibility", "交期可行性测算（无限产能，秒级）：每单理论完工日与超载工序热力图。", _SCHEMAS["get_feasibility"], _feasibility, category="预警"),
    Tool("get_warnings", "三级交期预警（红/黄/橙），扫描在制订单。", _SCHEMAS["get_warnings"], _warnings, category="预警"),
    Tool("get_risk_radar", "交付风险雷达：逐单风险等级/主因、瓶颈排队、技能缺口。", _SCHEMAS["get_risk_radar"], _radar, category="预警"),
    Tool("get_kpi", "当前版本 KPI：按期率、拖期、利用率、进度。", _SCHEMAS["get_kpi"], _kpi, category="排产"),
    Tool("get_current_schedule", "当前排产版本 + 全部工序任务 + 进度汇总。", _SCHEMAS["get_current_schedule"], _current, category="排产"),
    Tool("get_versions", "历史排产版本列表（最近 30 个）。", _SCHEMAS["get_versions"], _versions, category="排产"),
    Tool("diff_versions", "对比两个排产版本的工序差异（改期/换机/增删）。", _SCHEMAS["diff_versions"], _diff, category="排产"),
    Tool("report_progress", "工序报工（良品/报废/实际工时），报工即采工时。", _SCHEMAS["report_progress"], _report, category="报工", read_only=False),
    Tool("register_event", "登记设备故障/人员缺勤等现场异常，可自动触发重排。", _SCHEMAS["register_event"], _event, category="异常", read_only=False),
    Tool("get_capacity", "未来 N 天产能负荷预测。", _SCHEMAS["get_capacity"], _capacity, category="产能"),
    Tool("get_oee", "设备与整体 OEE（可用率/性能率/良品率）。", _SCHEMAS["get_oee"], _oee, category="产能"),
    Tool("get_dispatch", "当日派工单（含换型、冻结标识）。", _SCHEMAS["get_dispatch"], _dispatch, category="派工"),
    Tool("get_strategy_advice", "排产策略推荐与可解释因子。", _SCHEMAS["get_strategy_advice"], _advice, category="AI"),
    Tool("create_skill", "把可复用方法/流程沉淀成技能并写入技能库（同名覆盖更新），供以后复用。", _SCHEMAS["create_skill"], _skill_create, category="技能", read_only=False),
    Tool("list_skills", "列出技能库里的现有技能（含名称、用途、执行指引）。", _SCHEMAS["list_skills"], _skill_list, category="技能"),
    Tool("delete_skill", "按 name 或 id 删除技能库里的一个技能。", _SCHEMAS["delete_skill"], _skill_delete, category="技能", read_only=False),
]

TOOL_MAP: dict[str, Tool] = {t.name: t for t in TOOLS}

# 会改动数据的工具：只读模式下既不发给模型，也不允许执行
WRITE_TOOLS: set[str] = {t.name for t in TOOLS if not t.read_only}


def tool_schemas(allow_write: bool = True) -> list[dict]:
    """给模型的工具表；allow_write=False 时只保留只读工具。"""
    return [t.schema() for t in TOOLS if t.enabled() and (allow_write or t.read_only)]


def execute_tool(name: str, db: Session, params: dict, allow_write: bool = True) -> dict:
    tool = TOOL_MAP.get(name)
    if tool is None:
        return {"error": f"未知工具 {name}"}
    if not allow_write and not tool.read_only:
        return {"error": f"只读模式，未执行：{name}"}
    try:
        result = tool.fn(db, params or {})
        json.dumps(result, ensure_ascii=False, default=str)  # 校验可序列化
        return result
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{name} 执行失败：{exc}"}
