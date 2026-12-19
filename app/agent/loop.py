"""数智员工：本地智能体循环（OpenAI 工具调用协议）。

不依赖 opencode：只要配置了 LLM API Key 即可用。LLM 通过 tool_calls 选择工具，
本循环执行工具并把结果回填，直到模型给出最终答案或达到最大轮次。

``run_agent_stream`` 是流式版本（生成器）：模型正文按 token 增量吐出，工具调用
开始/结束各发一条事件，前端据此实时渲染；``run_agent`` 只是一次性消费它。
"""
from __future__ import annotations

import json
import logging
import time
from collections.abc import Iterator

from sqlalchemy.orm import Session

from ..ai import llm
from ..ai.config_store import get_config, llm_available
from .events import tool_label, tool_summary
from .skills import skill_catalog
from .tools import execute_tool, tool_schemas

log = logging.getLogger("aps.agent")

SYSTEM_PROMPT = (
    "你是「一木乐业精密加工车间」的数智排产员工，负责自动排班排产、控制产能、优化生产链路，"
    "并在需要时给出开发建议与改进思路。你可以调用工具查询主数据、测算交期、查看三级预警、"
    "执行排产、报工、登记异常、查看 KPI/产能/OEE/派工；可以用 search_documents/read_document "
    "检索并引用受控文档，用 propose_document_change 提交需人工审批的文档/结构变更；也可以把可复用的方法用 create_skill "
    "沉淀成技能，供以后复用。\n"
    "规则：先查再动；每次只依据工具返回的真实数据回答，不得编造订单、设备或数字；"
    "涉及写操作（排产/报工/登记事件/文档提案）前先向用户说明将做什么；排产只产生草稿，不能代替审批发布；"
    "文档结论附路径与行号；用简洁中文，先给结论再给依据。"
)

NO_LLM_MESSAGE = "大模型未配置：请在配置页或 CLI（aps config set）填入 API Key 后再试。"

READONLY_HINT = (
    "当前会话为只读权限：不能执行排产、报工或登记异常，只能查询与分析。"
    "如果用户要求写操作，请直接说明需要先把权限模式切换到「可执行」，不要尝试调用写工具。"
)


def _clean_history(history: list[dict] | None, limit: int = 12) -> list[dict]:
    """只保留 user/assistant 文本消息，避免把前端状态带进模型上下文。"""
    out: list[dict] = []
    for item in (history or [])[-limit:]:
        role = (item or {}).get("role")
        content = (item or {}).get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            out.append({"role": role, "content": content})
    return out


def _accumulate_tool_calls(acc: dict[int, dict], chunks: list[dict]) -> None:
    """把流式 tool_calls 分片按 index 累积成完整调用。"""
    for tc in chunks or []:
        idx = int(tc.get("index", len(acc)))
        entry = acc.setdefault(idx, {"id": "", "name": "", "arguments": ""})
        if tc.get("id"):
            entry["id"] = tc["id"]
        fn = tc.get("function") or {}
        if fn.get("name"):
            entry["name"] = fn.get("name")
        if fn.get("arguments"):
            entry["arguments"] += fn["arguments"]


def _tool_call_messages(acc: dict[int, dict]) -> list[dict]:
    return [
        {"id": e["id"] or f"call_{i}", "type": "function",
         "function": {"name": e["name"], "arguments": e["arguments"] or "{}"}}
        for i, e in sorted(acc.items())
    ]


def run_agent_stream(db: Session, question: str, history: list[dict] | None = None,
                     allow_write: bool = False, user=None) -> Iterator[dict]:
    """流式执行一轮对话，逐事件 yield（事件协议见 events.py）。

    allow_write=False 为只读模式：不给模型写工具，模型强行调用也只返回「未执行」。
    """
    if not llm_available():
        yield {"type": "error", "message": NO_LLM_MESSAGE}
        return

    cfg = get_config()
    agent_cfg = cfg.get("agent", {})
    max_rounds = int(agent_cfg.get("max_rounds", 8) or 8)
    system = agent_cfg.get("system_prompt") or SYSTEM_PROMPT
    try:
        catalog = skill_catalog(db)
    except Exception:  # noqa: BLE001 技能表缺失/损坏时静默降级，不影响对话
        catalog = ""
    if catalog:
        system = f"{system}\n\n{catalog}"
    if not allow_write:
        system = f"{system}\n{READONLY_HINT}"

    messages: list[dict] = [{"role": "system", "content": system}]
    messages.extend(_clean_history(history))
    messages.append({"role": "user", "content": question})

    tools = tool_schemas(allow_write=allow_write)
    trace: list[dict] = []
    spoken: list[str] = []  # 所有轮次输出的正文（前端按 delta 增量拼接）
    started = time.time()

    for round_no in range(1, max_rounds + 1):
        yield {"type": "status", "phase": "thinking", "round": round_no}

        content: list[str] = []
        calls: dict[int, dict] = {}
        received = False
        try:
            for delta in llm.stream_raw(messages, tools=tools):
                if delta.get("switch"):
                    sw = delta["switch"]
                    yield {"type": "status", "phase": "switch",
                           "message": f"API 源「{sw.get('from')}」不可用，已切换到「{sw.get('to')}」"}
                if delta["reasoning"]:
                    received = True
                    yield {"type": "reasoning", "text": delta["reasoning"]}
                if delta["content"]:
                    received = True
                    content.append(delta["content"])
                    yield {"type": "delta", "text": delta["content"]}
                if delta["tool_calls"]:
                    received = True
                    _accumulate_tool_calls(calls, delta["tool_calls"])
        except Exception as exc:  # noqa: BLE001
            if received:  # 已经吐过内容：直接报错，避免半截答案被当成结论
                yield {"type": "error", "message": f"大模型流式输出中断：{exc}"}
                return
            # 流式不可用（部分网关不支持 stream）时回退到一次性调用
            log.warning("LLM 流式调用失败，回退到一次性调用：%s", exc)
            msg = llm.chat_raw(messages, tools=tools)
            if msg is None:
                yield {"type": "error", "message": "大模型调用失败（网络或鉴权问题），请检查 LLM 配置。"}
                return
            text = (msg.get("content") or "").strip()
            if text:
                content.append(text)
                yield {"type": "delta", "text": text}
            for i, tc in enumerate(msg.get("tool_calls") or []):
                fn = tc.get("function") or {}
                calls[i] = {"id": tc.get("id", ""), "name": fn.get("name", ""),
                            "arguments": fn.get("arguments") or "{}"}

        text = "".join(content).strip()
        if text:
            spoken.append(text)
        tool_calls = _tool_call_messages(calls)
        assistant: dict = {"role": "assistant", "content": text or None}
        if tool_calls:
            assistant["tool_calls"] = tool_calls
        messages.append(assistant)

        if not tool_calls:
            break

        for tc in tool_calls:
            fn = tc["function"]
            name = fn.get("name", "")
            try:
                args = json.loads(fn.get("arguments") or "{}")
            except Exception:
                args = {}
            yield {"type": "tool", "name": name, "label": tool_label(name), "args": args, "state": "running"}
            t0 = time.perf_counter()
            result = execute_tool(name, db, args, allow_write=allow_write, user=user)
            ms = int((time.perf_counter() - t0) * 1000)
            trace.append({"tool": name, "args": args, "result": result})
            yield {
                "type": "tool", "name": name, "label": tool_label(name), "args": args,
                "state": "done", "ok": "error" not in result, "ms": ms,
                "summary": tool_summary(name, result), "result": result,
            }
            messages.append({
                "role": "tool",
                "tool_call_id": tc.get("id", ""),
                "content": json.dumps(result, ensure_ascii=False, default=str),
            })
    else:
        # 跑满轮次仍没有结论：让模型基于工具结果收个尾
        messages.append({"role": "user", "content": "请基于以上工具结果，用中文给出最终结论。"})
        closing: list[str] = []
        try:
            for delta in llm.stream_raw(messages):
                if delta["content"]:
                    closing.append(delta["content"])
                    yield {"type": "delta", "text": delta["content"]}
        except Exception:  # noqa: BLE001
            close = llm.chat(messages)
            if close:
                closing.append(close)
                yield {"type": "delta", "text": close}
        if closing:
            spoken.append("".join(closing).strip())

    reply = "\n\n".join(p for p in spoken if p) or "（已完成工具调用，但模型未给出最终结论）"
    yield {
        "type": "done", "ok": True, "reply": reply, "engine": "local",
        "tool_calls": len(trace), "trace": trace, "seconds": round(time.time() - started, 2),
    }


def run_agent(db: Session, question: str, history: list[dict] | None = None,
              allow_write: bool = True, user=None) -> dict:
    """一次性返回完整结果（供非流式接口 / CLI 使用），内部复用流式实现。"""
    parts: list[str] = []
    trace: list[dict] = []
    error = ""
    final = ""
    for event in run_agent_stream(db, question, history, allow_write=allow_write, user=user):
        kind = event["type"]
        if kind == "delta":
            parts.append(event["text"])
        elif kind == "tool" and event.get("state") == "done":
            trace.append({"tool": event["name"], "args": event["args"], "result": event.get("result")})
        elif kind == "error":
            error = event["message"]
        elif kind == "done":
            trace = event.get("trace") or trace
            final = event.get("reply") or ""
    if error:
        return {"reply": error, "trace": trace, "ok": False}
    return {"reply": final or "".join(parts).strip() or "（无回复）", "trace": trace, "ok": True,
            "tool_calls": len(trace)}
