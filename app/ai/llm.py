"""AI 决策层之四：大模型增强（OpenAI 兼容接口 + 工具调用 + 多源路由）。

连接参数由 config_store 管理（配置页 / CLI 写入 data/ai_config.json），
未配置时回退到环境变量 LLM_BASE_URL / LLM_API_KEY / LLM_MODEL。

多 API 源：调用按 `config_store.resolve_route()` 给出的顺序（主用 → 备用 → 其余启用源）
依次尝试，某个源在**尚未产出内容**前失败（网络/鉴权/5xx）就自动切到下一个源，
流式调用在切换时产出一条 `switch` 增量，调用方据此提示用户。
"""
from __future__ import annotations

import json
import logging

import httpx

from .config_store import resolve_llm, resolve_route

log = logging.getLogger("aps.llm")

_EMPTY = {"content": "", "reasoning": "", "tool_calls": []}


def available() -> bool:
    return bool(resolve_llm()["api_key"])


def route() -> list[dict]:
    """当前可用的 API 源顺序（主用在前）。"""
    return resolve_route()


def _payload(source: dict, messages: list[dict], tools: list[dict] | None,
             temperature: float | None, stream: bool) -> dict:
    payload: dict = {
        "model": source["model"],
        "messages": messages,
        "temperature": source["temperature"] if temperature is None else temperature,
    }
    if tools:
        payload["tools"] = tools
    if stream:
        payload["stream"] = True
    return payload


def _headers(source: dict) -> dict:
    return {"Authorization": f"Bearer {source['api_key']}", "Content-Type": "application/json"}


def _url(source: dict) -> str:
    return f"{source['base_url'].rstrip('/')}/chat/completions"


def _timeout(source: dict, timeout: float | None) -> httpx.Timeout:
    read = source["timeout"] if timeout is None else timeout
    return httpx.Timeout(read, connect=10.0)


def _sources(sources: list[dict] | None) -> list[dict]:
    return sources if sources is not None else resolve_route()


def chat_raw(messages: list[dict], tools: list[dict] | None = None,
             temperature: float | None = None, timeout: float | None = None,
             sources: list[dict] | None = None) -> dict | None:
    """返回完整 assistant 消息（含 content / tool_calls），全部源都失败返回 None。"""
    errors: list[str] = []
    for source in _sources(sources):
        try:
            resp = httpx.post(_url(source), headers=_headers(source),
                              json=_payload(source, messages, tools, temperature, stream=False),
                              timeout=_timeout(source, timeout))
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{source.get('name', source.get('id', '?'))}: {exc}")
            log.warning("API 源 %s 调用失败：%s", source.get("name"), exc)
    if errors:
        log.error("所有 API 源均不可用：%s", "；".join(errors))
    return None


def stream_raw(messages: list[dict], tools: list[dict] | None = None,
               temperature: float | None = None, timeout: float | None = None,
               sources: list[dict] | None = None):
    """流式调用（OpenAI 兼容 SSE），逐块 yield 增量字典。

    每个增量形如 ``{"content": str, "reasoning": str, "tool_calls": list}``：
    - content   助手正文增量（拼起来即完整回复）；
    - reasoning 推理链增量（部分模型提供 reasoning_content）；
    - tool_calls 工具调用增量（按 index 累积 arguments）；
    - switch    发生源切换时附带 ``{"from", "to", "reason"}``。

    连接/鉴权失败时自动切到下一个源；所有源都失败（或已产出内容后中断）抛异常。
    """
    ordered = _sources(sources)
    if not ordered:
        return
    errors: list[str] = []
    for index, source in enumerate(ordered):
        emitted = False
        try:
            with httpx.Client(timeout=_timeout(source, timeout)) as client:
                with client.stream("POST", _url(source), headers=_headers(source),
                                   json=_payload(source, messages, tools, temperature, stream=True)) as resp:
                    resp.raise_for_status()
                    for line in resp.iter_lines():
                        if not line or not line.startswith("data:"):
                            continue
                        data = line[5:].strip()
                        if data == "[DONE]":
                            return
                        try:
                            chunk = json.loads(data)
                        except Exception:
                            continue
                        choices = chunk.get("choices") or []
                        if not choices:
                            continue
                        delta = choices[0].get("delta") or {}
                        emitted = True
                        yield {
                            "content": delta.get("content") or "",
                            "reasoning": delta.get("reasoning_content") or delta.get("reasoning") or "",
                            "tool_calls": delta.get("tool_calls") or [],
                        }
            return
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{source.get('name', source.get('id', '?'))}: {exc}")
            log.warning("API 源 %s 流式调用失败：%s", source.get("name"), exc)
            if emitted:  # 已经吐过内容：不能中途换源，否则回复会前后串味
                raise
            if index + 1 < len(ordered):
                nxt = ordered[index + 1]
                yield {**_EMPTY, "switch": {
                    "from": source.get("name", ""), "to": nxt.get("name", ""), "reason": str(exc)[:120],
                }}
    raise RuntimeError("所有 API 源均不可用：" + "；".join(errors))


def chat(messages: list[dict], temperature: float = 0.2, timeout: float = 20.0,
         sources: list[dict] | None = None) -> str | None:
    msg = chat_raw(messages, temperature=temperature, timeout=timeout, sources=sources)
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
