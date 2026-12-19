"""数智员工 API：LLM/Agent/opencode 配置读写、连接测试、本地智能体运行、会话历史、自动巡检。

权限：配置读取/工具列表/历史记录需登录（历史按账号隔离）；配置写入/连接测试/生成 opencode 文件仅 admin；
智能体运行与自动巡检 admin/planner。
"""
from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime
from types import SimpleNamespace

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from .. import ops, security
from ..agent import automation, documents, history, opencode_client, opencode_gen
from ..agent.events import sse
from ..agent.loop import run_agent
from ..agent.skills import create_skill, delete_skill, import_skill, list_skills, update_skill
from ..agent.skills import serialize as serialize_skill
from ..agent.stream import stream_agent
from ..agent.tools import TOOLS
from ..ai import llm
from ..ai.config_store import (
    activate_source,
    get_config,
    llm_available,
    resolve_llm,
    set_config,
    source_by_id,
)
from ..database import SessionLocal, get_db
from ..domain import BusinessRuleError
from ..models_ext import AgentAutomation, AgentAutomationRun

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.get("/config")
def read_config(user: "object" = Depends(security.get_current_user)) -> dict:
    return get_config()


@router.put("/config")
def write_config(payload: dict, request: Request,
                 user: "object" = Depends(security.require_roles("admin")),
                 db: Session = Depends(get_db)) -> dict:
    llm_patch = payload.get("llm") or {}
    if isinstance(llm_patch, dict):
        key = llm_patch.get("api_key")
        if not key or "****" in str(key):  # 打码值 / 空值不回写，保留原密钥
            llm_patch.pop("api_key", None)
    cfg = set_config(payload)  # sources 里的打码/空密钥同样由 config_store 保留原值
    ops.audit(db, user, "ai.config", "ai_config", {"fields": sorted(payload.keys())},
              request.client.host if request.client else "")
    return cfg


@router.post("/config/test")
def test_config(request: Request, payload: dict | None = None,
                user: "object" = Depends(security.require_roles("admin"))) -> dict:
    """测试连接：默认测当前主用源；也可指定 source_id，或直接给未保存的连接参数。"""
    payload = payload or {}
    source = None
    if payload.get("source_id"):
        source = source_by_id(str(payload["source_id"]))
        if source is None:
            raise HTTPException(404, "API 源不存在")
    elif payload.get("base_url"):
        source = {
            "id": "draft", "name": payload.get("name") or "未保存的源",
            "base_url": str(payload["base_url"]).rstrip("/"),
            "api_key": str(payload.get("api_key") or ""),
            "model": str(payload.get("model") or ""),
            "temperature": 0.2, "timeout": 20.0, "enabled": True,
        }
    if source is None:
        if not llm_available():
            raise HTTPException(400, "未配置 API Key")
        source = resolve_llm()
    if not source.get("api_key"):
        raise HTTPException(400, "该 API 源未配置 API Key")

    message = payload.get("message", "请回复「连接成功」四个字。")
    reply = llm.chat([{"role": "user", "content": message}], timeout=20, sources=[source])
    if reply is None:
        raise HTTPException(502, "连接失败：请检查 base_url / api_key / 模型 / 网络")
    return {"ok": True, "model": source["model"], "source": source.get("name", ""), "reply": reply}


@router.post("/sources/{source_id}/activate")
def activate(source_id: str, request: Request,
             user: "object" = Depends(security.require_roles("admin")),
             db: Session = Depends(get_db)) -> dict:
    """一键切换当前主用 API 源（原主用自动降为备用）。"""
    try:
        cfg = activate_source(source_id)
    except KeyError:
        raise HTTPException(404, "API 源不存在") from None
    ops.audit(db, user, "ai.source.activate", source_id, {}, request.client.host if request.client else "")
    return cfg


@router.get("/tools")
def list_tools(user: "object" = Depends(security.get_current_user)) -> list[dict]:
    cfg = get_config()
    toggles = cfg.get("tools", {})
    return [
        {"name": t.name, "description": t.description, "category": t.category,
         "read_only": t.read_only, "enabled": toggles.get(t.name, True)}
        for t in TOOLS
    ]


# ---------------------------------------------------------------- 受控文档

@router.get("/documents")
def document_list(user: "object" = Depends(security.get_current_user),
                  db: Session = Depends(get_db)) -> list[dict]:
    return documents.list_documents(db)


@router.get("/documents/search")
def document_search(query: str, limit: int = 8,
                    user: "object" = Depends(security.get_current_user),
                    db: Session = Depends(get_db)) -> dict:
    try:
        return documents.search_documents(db, query, limit)
    except BusinessRuleError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc


@router.get("/documents/content")
def document_content(path: str, offset: int = 1, limit: int = 160,
                     user: "object" = Depends(security.get_current_user),
                     db: Session = Depends(get_db)) -> dict:
    try:
        return documents.read_document(db, path, offset, limit)
    except BusinessRuleError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc


@router.post("/documents/{proposal_id}/review")
def document_review(proposal_id: int, payload: dict, request: Request,
                    user: "object" = Depends(security.require_roles("admin")),
                    db: Session = Depends(get_db)) -> dict:
    try:
        result = documents.review_change(db, proposal_id, bool((payload or {}).get("approve")),
                                         getattr(user, "username", ""), actor=user)
    except BusinessRuleError as exc:
        db.rollback()
        raise HTTPException(exc.status_code, str(exc)) from exc
    return result


# ---------------------------------------------------------------- 技能库

@router.get("/skills")
def skill_list(user: "object" = Depends(security.get_current_user),
               db: Session = Depends(get_db)) -> list[dict]:
    """技能库列表（登录即可读；技能全局共享）。"""
    return [serialize_skill(s) for s in list_skills(db)]


@router.post("/skills")
def skill_create(payload: dict, request: Request,
                 user: "object" = Depends(security.require_roles("planner", "admin")),
                 db: Session = Depends(get_db)) -> dict:
    """新建技能（结构化表单）。"""
    payload = payload or {}
    skill, err = create_skill(
        db,
        name=str(payload.get("name") or ""),
        title=str(payload.get("title") or ""),
        description=str(payload.get("description") or ""),
        instructions=str(payload.get("instructions") or ""),
        category=str(payload.get("category") or "通用"),
        source=str(payload.get("source") or "created"),
        created_by=getattr(user, "username", ""),
        enabled=bool(payload.get("enabled", True)),
        actor=user, audit_action="ai.skill.create", audit_ip=request.client.host if request.client else "",
    )
    if err:
        raise HTTPException(400, err)
    return {"skill": serialize_skill(skill)}


@router.post("/skills/import")
def skill_import(payload: dict, request: Request,
                 user: "object" = Depends(security.require_roles("planner", "admin")),
                 db: Session = Depends(get_db)) -> dict:
    """导入技能：接受 JSON / Markdown（frontmatter）/ 纯文本。

    请求体两种形式：``{"text": "..."}``（粘贴文本自动解析），或直接给结构化字段。
    """
    payload = payload or {}
    raw = payload.get("text")
    if raw is None and payload.get("definition") is not None:
        raw = payload["definition"]
    if raw is None:
        raw = {k: v for k, v in payload.items() if k in ("name", "title", "description", "instructions", "category")}
    skill, err = import_skill(db, raw, created_by=getattr(user, "username", ""), actor=user,
                             audit_ip=request.client.host if request.client else "")
    if err:
        raise HTTPException(400, err)
    return {"skill": serialize_skill(skill)}


@router.patch("/skills/{skill_id}")
def skill_update(skill_id: int, payload: dict, request: Request,
                 user: "object" = Depends(security.require_roles("planner", "admin")),
                 db: Session = Depends(get_db)) -> dict:
    """更新技能字段（name/title/description/instructions/category/enabled）。"""
    payload = payload or {}
    fields = {k: payload[k] for k in ("name", "title", "description", "instructions", "category", "enabled")
              if k in payload}
    skill, err = update_skill(db, skill_id, actor=user, audit_ip=request.client.host if request.client else "",
                              **fields)
    if err:
        raise HTTPException(400, err)
    return {"skill": serialize_skill(skill)}


@router.delete("/skills/{skill_id}")
def skill_delete(skill_id: int, request: Request,
                 user: "object" = Depends(security.require_roles("planner", "admin")),
                 db: Session = Depends(get_db)) -> dict:
    if not delete_skill(db, skill_id, actor=user, audit_action="ai.skill.delete",
                        audit_ip=request.client.host if request.client else ""):
        raise HTTPException(404, "技能不存在")
    return {"ok": True}


@router.post("/run")
def run(payload: dict, request: Request,
        user: "object" = Depends(security.require_roles("planner", "admin")),
        db: Session = Depends(get_db)) -> dict:
    message = (payload or {}).get("message", "").strip()
    if not message:
        raise HTTPException(400, "message 不能为空")
    history_messages = (payload or {}).get("history") or []
    result = run_agent(db, message, history_messages, allow_write=str(payload.get("mode") or "read") == "write",
                       user=user)
    if result["ok"] and result.get("tool_calls"):
        ops.audit(db, user, "ai.agent.run", "agent", {"message": message, "tool_calls": result["tool_calls"]},
                  request.client.host if request.client else "")
    return result


@router.post("/agent/chat")
def agent_chat(payload: dict, request: Request,
               user: "object" = Depends(security.require_roles("planner", "admin")),
               db: Session = Depends(get_db)) -> dict:
    """数智员工对话（一次性返回，不落历史）。带 session_id 实现多轮连续。"""
    message = (payload or {}).get("message", "").strip()
    if not message:
        raise HTTPException(400, "message 不能为空")
    session_id = (payload or {}).get("session_id")
    result = opencode_client.chat(message, session_id=session_id, actor=getattr(user, "username", ""),
                                  readonly=str(payload.get("mode") or "read").lower() != "write")
    if result.get("ok"):
        ops.audit(db, user, "ai.agent.opencode", "opencode", {"message": message},
                  request.client.host if request.client else "")
    return result


# ---------------------------------------------------------------- 会话历史

@router.get("/chat/sessions")
def chat_sessions(user: "object" = Depends(security.get_current_user),
                  db: Session = Depends(get_db)) -> list[dict]:
    return history.list_sessions(db, getattr(user, "username", ""), 30)


@router.get("/chat/sessions/{chat_id}")
def chat_session_detail(chat_id: int, user: "object" = Depends(security.get_current_user),
                        db: Session = Depends(get_db)) -> dict:
    chat = history.get_session(db, chat_id, getattr(user, "username", ""))
    if chat is None:
        raise HTTPException(404, "会话不存在")
    return {
        "session": history.serialize_session(db, chat),
        "messages": [history.serialize_message(m) for m in history.messages(db, chat.id)],
        "agent_session_id": chat.agent_session_id or "",
    }


@router.delete("/chat/sessions/{chat_id}")
def chat_session_delete(chat_id: int, user: "object" = Depends(security.get_current_user),
                        db: Session = Depends(get_db)) -> dict:
    chat = history.get_session(db, chat_id, getattr(user, "username", ""))
    if chat is None:
        raise HTTPException(404, "会话不存在")
    history.delete_session(db, chat)
    return {"ok": True}


# ---------------------------------------------------------------- 自动巡检

def _own_automation(db: Session, automation_id: int, username: str):
    row = (db.query(AgentAutomation)
           .filter(AgentAutomation.id == automation_id, AgentAutomation.username == username)
           .first())
    if row is None:
        raise HTTPException(404, "巡检任务不存在")
    return row


def _parse_weekdays(raw: object) -> list[int]:
    days = sorted({int(d) for d in (raw or []) if 0 <= int(d) <= 6}) if isinstance(raw, list) else []
    return days


@router.get("/automations/kinds")
def automation_kinds(user: "object" = Depends(security.require_roles("planner", "admin"))) -> list[dict]:
    return automation.describe_kinds()


@router.get("/automations")
def automation_list(user: "object" = Depends(security.require_roles("planner", "admin")),
                    db: Session = Depends(get_db)) -> list[dict]:
    rows = (db.query(AgentAutomation)
            .filter(AgentAutomation.username == getattr(user, "username", ""))
            .order_by(AgentAutomation.id.desc())
            .all())
    return [automation.serialize_automation(r) for r in rows]


@router.post("/automations")
def automation_create(payload: dict, request: Request,
                      user: "object" = Depends(security.require_roles("planner", "admin")),
                      db: Session = Depends(get_db)) -> dict:
    kind = str((payload or {}).get("kind") or "")
    if kind not in automation.KINDS:
        raise HTTPException(400, "未知巡检种类")
    time_of_day = str((payload or {}).get("time_of_day") or "08:00")
    weekdays = _parse_weekdays((payload or {}).get("weekdays"))
    now = datetime.now()
    row = AgentAutomation(
        username=getattr(user, "username", ""),
        name=str((payload or {}).get("name") or automation.KINDS[kind]["label"])[:80],
        kind=kind, time_of_day=time_of_day, weekdays=weekdays, enabled=True,
        next_run_at=automation.next_run(time_of_day, weekdays, now),
        created_at=now, updated_at=now,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    ops.audit(db, user, "ai.automation.create", str(row.id), {"kind": kind, "time": time_of_day, "weekdays": weekdays},
              request.client.host if request.client else "")
    return automation.serialize_automation(row)


@router.patch("/automations/{automation_id}")
def automation_update(automation_id: int, payload: dict, request: Request,
                      user: "object" = Depends(security.require_roles("planner", "admin")),
                      db: Session = Depends(get_db)) -> dict:
    row = _own_automation(db, automation_id, getattr(user, "username", ""))
    payload = payload or {}
    if "kind" in payload:
        if payload["kind"] not in automation.KINDS:
            raise HTTPException(400, "未知巡检种类")
        row.kind = str(payload["kind"])
    if "name" in payload:
        row.name = str(payload["name"] or "")[:80] or automation.KINDS[row.kind]["label"]
    if "time_of_day" in payload:
        row.time_of_day = str(payload["time_of_day"] or "08:00")
    if "weekdays" in payload:
        row.weekdays = _parse_weekdays(payload["weekdays"])
    if "enabled" in payload:
        row.enabled = bool(payload["enabled"])
    now = datetime.now()
    row.next_run_at = automation.next_run(row.time_of_day, row.weekdays, now) if row.enabled else None
    row.updated_at = now
    db.commit()
    db.refresh(row)
    ops.audit(db, user, "ai.automation.update", str(row.id), {"enabled": row.enabled, "time": row.time_of_day},
              request.client.host if request.client else "")
    return automation.serialize_automation(row)


@router.delete("/automations/{automation_id}")
def automation_delete(automation_id: int, request: Request,
                      user: "object" = Depends(security.require_roles("planner", "admin")),
                      db: Session = Depends(get_db)) -> dict:
    row = _own_automation(db, automation_id, getattr(user, "username", ""))
    db.query(AgentAutomationRun).filter(AgentAutomationRun.automation_id == row.id).delete()
    db.delete(row)
    db.commit()
    ops.audit(db, user, "ai.automation.delete", str(automation_id), {},
              request.client.host if request.client else "")
    return {"ok": True}


@router.post("/automations/{automation_id}/run")
def automation_run(automation_id: int, request: Request,
                   user: "object" = Depends(security.require_roles("planner", "admin")),
                   db: Session = Depends(get_db)) -> dict:
    row = _own_automation(db, automation_id, getattr(user, "username", ""))
    run = automation.run_automation(db, row, trigger="manual")
    ops.audit(db, user, "ai.automation.run", str(row.id), {"kind": row.kind, "status": run.status},
              request.client.host if request.client else "")
    return {"run": automation.serialize_run(run), "automation": automation.serialize_automation(row)}


@router.get("/automations/{automation_id}/runs")
def automation_runs(automation_id: int, limit: int = 20,
                    user: "object" = Depends(security.require_roles("planner", "admin")),
                    db: Session = Depends(get_db)) -> list[dict]:
    row = _own_automation(db, automation_id, getattr(user, "username", ""))
    rows = (db.query(AgentAutomationRun)
            .filter(AgentAutomationRun.automation_id == row.id)
            .order_by(AgentAutomationRun.id.desc())
            .limit(min(max(limit, 1), 100))
            .all())
    return [automation.serialize_run(r) for r in rows]


# ---------------------------------------------------------------- 流式对话

@router.post("/agent/chat/stream")
def agent_chat_stream(payload: dict, request: Request,
                      user: "object" = Depends(security.require_roles("planner", "admin"))) -> StreamingResponse:
    """数智员工流式对话（SSE）：正文增量、工具调用进度、结束事件逐条推送，并落会话历史。

    请求体：{message, chat_id?, session_id?, history?, engine?, mode?}，engine 取 auto / local / opencode；
    mode 取 read（只读）/ write（可执行），缺省 read；写工具受账号 RBAC 和业务规则双重约束。
    传 chat_id 续接历史会话（上下文与外部引擎会话号都从历史里取），不传则新建会话。
    响应：``text/event-stream``，每条事件一行 ``data: {json}``（事件协议见 app/agent/events.py）。
    """
    message = (payload or {}).get("message", "").strip()
    if not message:
        raise HTTPException(400, "message 不能为空")
    chat_id = (payload or {}).get("chat_id")
    session_id = (payload or {}).get("session_id")
    explicit_history = (payload or {}).get("history") or []
    engine = (payload or {}).get("engine") or "auto"
    readonly = str((payload or {}).get("mode") or "read").lower() != "write"
    # 依赖注入的会话在响应返回后即关闭，这里只取标量，生成器里用自己的会话
    username = getattr(user, "username", "system")
    actor = SimpleNamespace(username=username, role=getattr(user, "role", ""))
    ip = request.client.host if request.client else ""

    def generate() -> Iterator[str]:
        db = SessionLocal()
        tools_used: list[str] = []
        acc = {"content": "", "reasoning": "", "error": "", "engine": "", "seconds": 0.0}
        tools_log: list[dict] = []
        chat = None
        sid = session_id
        try:
            chat = history.get_session(db, chat_id, username)
            if chat is None:
                chat = history.create_session(db, username, message, engine)
                context = list(explicit_history)
            else:
                context = history.as_history(db, chat)  # 已落库的历史即上下文
                if not sid and chat.agent_session_id:
                    sid = chat.agent_session_id
            history.append_message(db, chat, "user", message)

            for event in stream_agent(db, message, history=context, session_id=sid, engine=engine,
                                      readonly=readonly, actor=username, user=actor):
                kind = event["type"]
                if kind == "delta":
                    acc["content"] += event["text"]
                elif kind == "reasoning":
                    acc["reasoning"] += event["text"]
                elif kind == "tool":
                    if event.get("state") == "done":
                        tools_used.append(event["name"])
                    chip = {k: event.get(k) for k in ("name", "label", "state", "ok", "ms", "summary", "args")}
                    if event.get("state") == "done":
                        # 用最终状态覆盖同名的 running 记录，历史里只留结果
                        for i in range(len(tools_log) - 1, -1, -1):
                            if tools_log[i].get("name") == event["name"] and tools_log[i].get("state") == "running":
                                tools_log[i] = chip
                                break
                        else:
                            tools_log.append(chip)
                    else:
                        tools_log.append(chip)
                elif kind == "error":
                    acc["error"] = event.get("message", "")
                elif kind == "session":
                    if event.get("session_id"):
                        chat.agent_session_id = event["session_id"]
                elif kind == "done":
                    acc["engine"] = event.get("engine", "")
                    acc["seconds"] = event.get("seconds") or 0
                    if event.get("session_id"):
                        chat.agent_session_id = event["session_id"]
                if kind in ("start", "done", "session"):
                    event["chat_id"] = chat.id
                    event["mode"] = "read" if readonly else "write"
                event.pop("result", None)  # 工具原始结果可能很大，不推给前端
                event.pop("trace", None)
                yield sse(event)
        except GeneratorExit:
            raise
        except Exception as exc:  # noqa: BLE001
            acc["error"] = acc["error"] or f"对话失败：{exc}"
            yield sse({"type": "error", "message": acc["error"]})
        finally:
            if chat is not None:  # 中途断开也把已生成的部分落库
                try:
                    history.append_message(
                        db, chat, "assistant", acc["content"], reasoning=acc["reasoning"],
                        tools=tools_log, error=acc["error"], engine=acc["engine"], seconds=acc["seconds"],
                    )
                except Exception:  # noqa: BLE001 落库失败不影响对话
                    pass
            if tools_used:
                try:
                    ops.audit(db, actor, "ai.agent.stream", "agent",
                              {"message": message, "engine": engine, "mode": "read" if readonly else "write",
                               "tools": tools_used}, ip)
                except Exception:  # noqa: BLE001
                    pass
            db.close()

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


@router.post("/opencode/export")
def export_opencode(user: "object" = Depends(security.require_roles("admin"))) -> dict:
    return opencode_gen.write_project_files()
