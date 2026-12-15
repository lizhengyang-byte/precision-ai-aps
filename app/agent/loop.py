"""数智员工：本地智能体循环（OpenAI 工具调用协议）。

不依赖 opencode：只要配置了 LLM API Key 即可用。LLM 通过 tool_calls 选择工具，
本循环执行工具并把结果回填，直到模型给出最终答案或达到最大轮次。
"""
from __future__ import annotations

import json
import logging

from sqlalchemy.orm import Session

from ..ai import llm
from ..ai.config_store import get_config, llm_available
from .tools import execute_tool, tool_schemas

log = logging.getLogger("aps.agent")

SYSTEM_PROMPT = (
    "你是「一木乐业精密加工车间」的数智排产员工，负责自动排班排产、控制产能、优化生产链路，"
    "并在需要时给出开发建议与改进思路。你可以调用工具查询主数据、测算交期、查看三级预警、"
    "执行排产、报工、登记异常、查看 KPI/产能/OEE/派工。\n"
    "规则：先查再动；每次只依据工具返回的真实数据回答，不得编造订单、设备或数字；"
    "涉及写操作（排产/报工/登记事件）前先向用户说明将做什么；用简洁中文，先给结论再给依据。"
)


def run_agent(db: Session, question: str, history: list[dict] | None = None) -> dict:
    if not llm_available():
        return {
            "reply": "大模型未配置：请在配置页或 CLI（aps config set）填入 API Key 后再试。",
            "trace": [], "ok": False,
        }

    cfg = get_config()
    agent_cfg = cfg.get("agent", {})
    max_rounds = int(agent_cfg.get("max_rounds", 8) or 8)
    system = agent_cfg.get("system_prompt") or SYSTEM_PROMPT

    messages: list[dict] = [{"role": "system", "content": system}]
    messages.extend(history or [])
    messages.append({"role": "user", "content": question})

    tools = tool_schemas()
    trace: list[dict] = []
    final = ""

    for _ in range(max_rounds):
        msg = llm.chat_raw(messages, tools=tools)
        if msg is None:
            return {"reply": "大模型调用失败（网络或鉴权问题），请检查 LLM 配置。",
                    "trace": trace, "ok": False}
        messages.append(msg)
        tool_calls = msg.get("tool_calls") or []
        if not tool_calls:
            final = (msg.get("content") or "").strip()
            break
        for tc in tool_calls:
            fn = tc.get("function", {})
            name = fn.get("name", "")
            try:
                args = json.loads(fn.get("arguments") or "{}")
            except Exception:
                args = {}
            result = execute_tool(name, db, args)
            trace.append({"tool": name, "args": args, "result": result})
            messages.append({
                "role": "tool",
                "tool_call_id": tc.get("id", ""),
                "content": json.dumps(result, ensure_ascii=False, default=str),
            })

    if not final:
        close = llm.chat(messages + [{"role": "user", "content": "请基于以上工具结果，用中文给出最终结论。"}])
        final = close or "（已完成工具调用，但模型未给出最终结论）"

    return {"reply": final, "trace": trace, "ok": True, "tool_calls": len(trace)}
