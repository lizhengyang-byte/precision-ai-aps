"""数智员工 API：LLM/Agent/opencode 配置读写、连接测试、本地智能体运行。

权限：配置读取/工具列表需登录；配置写入/连接测试/生成 opencode 文件仅 admin；
智能体运行 admin/planner。
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .. import ops, security
from ..ai import llm
from ..ai.config_store import get_config, llm_available, resolve_llm, set_config
from ..agent import opencode_client, opencode_gen
from ..agent.loop import run_agent
from ..agent.tools import TOOLS
from ..database import get_db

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
    cfg = set_config(payload)
    ops.audit(db, user, "ai.config", "ai_config", {"fields": sorted(payload.keys())},
              request.client.host if request.client else "")
    return cfg


@router.post("/config/test")
def test_config(request: Request, payload: dict | None = None,
                user: "object" = Depends(security.require_roles("admin"))) -> dict:
    if not llm_available():
        raise HTTPException(400, "未配置 API Key")
    message = (payload or {}).get("message", "请回复「连接成功」四个字。")
    reply = llm.chat([{"role": "user", "content": message}], timeout=15)
    if reply is None:
        raise HTTPException(502, "连接失败：请检查 base_url / api_key / 网络")
    return {"ok": True, "model": resolve_llm()["model"], "reply": reply}


@router.get("/tools")
def list_tools(user: "object" = Depends(security.get_current_user)) -> list[dict]:
    cfg = get_config()
    toggles = cfg.get("tools", {})
    return [
        {"name": t.name, "description": t.description, "category": t.category,
         "read_only": t.read_only, "enabled": toggles.get(t.name, True)}
        for t in TOOLS
    ]


@router.post("/run")
def run(payload: dict, request: Request,
        user: "object" = Depends(security.require_roles("planner", "admin")),
        db: Session = Depends(get_db)) -> dict:
    message = (payload or {}).get("message", "").strip()
    if not message:
        raise HTTPException(400, "message 不能为空")
    history = (payload or {}).get("history") or []
    result = run_agent(db, message, history)
    if result["ok"] and result.get("tool_calls"):
        ops.audit(db, user, "ai.agent.run", "agent", {"message": message, "tool_calls": result["tool_calls"]},
                  request.client.host if request.client else "")
    return result


@router.post("/agent/chat")
def agent_chat(payload: dict, request: Request,
               user: "object" = Depends(security.require_roles("planner", "admin")),
               db: Session = Depends(get_db)) -> dict:
    """数智员工对话（opencode 驱动，替代原生智能体循环）。带 session_id 实现多轮连续。"""
    message = (payload or {}).get("message", "").strip()
    if not message:
        raise HTTPException(400, "message 不能为空")
    session_id = (payload or {}).get("session_id")
    result = opencode_client.chat(message, session_id=session_id)
    if result.get("ok"):
        ops.audit(db, user, "ai.agent.opencode", "opencode", {"message": message},
                  request.client.host if request.client else "")
    return result


@router.post("/opencode/export")
def export_opencode(user: "object" = Depends(security.require_roles("admin"))) -> dict:
    return opencode_gen.write_project_files()
