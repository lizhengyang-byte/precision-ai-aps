"""数智员工流式对话编排：引擎选择 + 统一事件流（供 SSE 端点与 CLI 复用）。

引擎：
- local    内置智能体循环（loop.py）：LLM 流式输出，token 级增量 + 工具事件；
- opencode opencode 子进程（opencode_client.py）：片段级增量 + 工具事件 + 多轮 session；
- rules    未配置大模型时的兜底：只做确定性指令解析，并提示如何启用对话。

``engine="auto"`` 时在 opencode 可用且配置启用时优先使用扩展引擎，否则用内置循环；
opencode 启动失败时仅在本轮尚未产生正文/写操作前回退。
"""
from __future__ import annotations

from collections.abc import Iterator

from sqlalchemy.orm import Session

from ..ai.config_store import get_config, llm_available, resolve_llm
from ..ai.nlu import parse_instruction
from . import opencode_client
from .loop import NO_LLM_MESSAGE, run_agent_stream

ENGINES = ("auto", "local", "opencode")


def resolve_engine(requested: str | None) -> str:
    req = (requested or "auto").lower()
    if req not in ENGINES:
        req = "auto"
    if req == "auto":
        cfg = get_config().get("opencode", {})
        return "opencode" if cfg.get("enabled", True) and opencode_client.available() else "local"
    if req == "opencode" and not opencode_client.available():
        return "local"
    return req


def _rules_fallback(db: Session, message: str) -> Iterator[dict]:
    """未配置大模型：给出配置指引 + 确定性指令解析结果。"""
    from .. import models

    parsed = parse_instruction(
        message,
        orders=db.query(models.Order).all(),
        machines=db.query(models.Machine).all(),
        workers=db.query(models.Worker).all(),
    )
    lines = [NO_LLM_MESSAGE, "", "在配置页填入 API Key 后即可启用流式对话；在此之前可以先用规则解析：",
             f"· 意图：{parsed['intent']}（置信度 {parsed['confidence']:.0%}）",
             f"· 解析：{parsed['explanation']}"]
    text = "\n".join(lines)
    yield {"type": "delta", "text": text}
    yield {"type": "done", "ok": True, "reply": text, "engine": "rules", "session_id": None,
           "tool_calls": 0, "seconds": 0}


def stream_agent(db: Session, message: str, history: list[dict] | None = None,
                 session_id: str | None = None, engine: str = "auto", readonly: bool = True,
                 actor: str = "", user=None) -> Iterator[dict]:
    """执行一轮对话并逐事件 yield（事件协议见 events.py）。

    readonly=True 为只读权限：两种引擎都只暴露/只允许只读工具。
    """
    if not llm_available():
        yield {"type": "start", "engine": "rules", "model": ""}
        yield from _rules_fallback(db, message)
        return

    requested = (engine or "auto").lower()
    if requested == "opencode" and not opencode_client.available():
        yield {"type": "status", "phase": "fallback",
               "message": "未找到 opencode，已切换到内置智能体（opencode 未安装或路径不对）"}
    target = resolve_engine(requested)
    active = resolve_llm()
    yield {"type": "start", "engine": target, "model": active["model"], "source": active.get("name", "")}

    if target == "opencode":
        yield from opencode_client.chat_stream(message, session_id=session_id, readonly=readonly, actor=actor)
    else:
        yield from run_agent_stream(db, message, history, allow_write=not readonly, user=user)
