"""AI 决策层之四：大模型增强（OpenAI 兼容接口 + 工具调用）。

连接参数由 config_store 管理（配置页 / CLI 写入 data/ai_config.json），
未配置时回退到环境变量 LLM_BASE_URL / LLM_API_KEY / LLM_MODEL。
"""
from __future__ import annotations

import json

import httpx

from .config_store import resolve_llm


def available() -> bool:
    return bool(resolve_llm()["api_key"])


def _post(messages: list[dict], tools: list[dict] | None = None,
          temperature: float | None = None, timeout: float | None = None) -> dict:
    s = resolve_llm()
    payload: dict = {
        "model": s["model"],
        "messages": messages,
        "temperature": s["temperature"] if temperature is None else temperature,
    }
    if tools:
        payload["tools"] = tools
    resp = httpx.post(
        f"{s['base_url'].rstrip('/')}/chat/completions",
        headers={"Authorization": f"Bearer {s['api_key']}", "Content-Type": "application/json"},
        json=payload,
        timeout=s["timeout"] if timeout is None else timeout,
    )
    resp.raise_for_status()
    return resp.json()


def chat_raw(messages: list[dict], tools: list[dict] | None = None,
             temperature: float | None = None, timeout: float | None = None) -> dict | None:
    """返回完整 assistant 消息（含 content / tool_calls），失败返回 None。"""
    if not available():
        return None
    try:
        data = _post(messages, tools=tools, temperature=temperature, timeout=timeout)
        return data["choices"][0]["message"]
    except Exception:
        return None


def chat(messages: list[dict], temperature: float = 0.2, timeout: float = 20.0) -> str | None:
    msg = chat_raw(messages, temperature=temperature, timeout=timeout)
    if msg is None:
        return None
    return (msg.get("content") or "").strip() or None


def narrate(payload: dict, question: str) -> str | None:
    """把结构化指标交给模型润色，失败则返回 None 由调用方回退。"""
    system = (
        "你是精密加工车间的排产计划员助手。只能依据给出的JSON数据回答，"
        "不得编造订单、设备或数字；用简洁中文，先给结论再给依据。"
    )
    return chat(
        [
            {"role": "system", "content": system},
            {"role": "user", "content": f"问题：{question}\n数据：{json.dumps(payload, ensure_ascii=False)}"},
        ]
    )
