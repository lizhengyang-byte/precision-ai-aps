"""opencode 客户端：把 opencode 作为数智员工引擎（替代原生智能体循环）。

两种驱动方式，前端拿到的是同一套事件（见 events.py）：

1. **服务端事件流（默认，token 级流式）**：拉起 `opencode serve`，用 HTTP API 发提示词、
   订阅 `/event` SSE，`message.part.delta` 就是 token 级增量。见 `opencode_http.py`。
2. **CLI 子进程（回退，片段级流式）**：`opencode run --pure --format json [--session <id>] <message>`，
   解析 NDJSON 事件流。opencode 的 json 模式只在文本片段**结束**时发事件，所以正文按片段到达。

`chat_stream` 优先用服务端，不可用时自动回退 CLI；`chat` 只是一次性消费它。
"""
from __future__ import annotations

import json
import logging
import os
import shutil
import subprocess
import threading
import time
from collections.abc import Iterator
from queue import Empty, Queue

from ..ai.config_store import get_config, resolve_llm
from . import opencode_gen
from .events import normalize_tool_name, tool_label, tool_summary

log = logging.getLogger("aps.opencode")

ROOT = opencode_gen.ROOT


def command() -> str:
    return (get_config().get("opencode", {}).get("command")) or "opencode"


def available() -> bool:
    return shutil.which(command()) is not None


def run_env(readonly: bool = True, actor: str = "") -> dict:
    """把配置页/CLI 里的 LLM 连接参数以环境变量注入 opencode。

    readonly=True 时注入 APS_AGENT_READONLY=1，MCP 桥接据此只暴露只读工具。

    可选 `APS_OPENCODE_DATA_HOME`：把 opencode 的数据/配置/缓存目录挪到指定位置
    （默认在用户主目录下），受限环境下主目录不可写时用得上。
    """
    llm = resolve_llm()
    env = os.environ.copy()
    env["APS_LLM_API_KEY"] = llm["api_key"]
    env["APS_LLM_BASE_URL"] = llm["base_url"]
    env["APS_LLM_MODEL"] = llm["model"]
    env["APS_AGENT_READONLY"] = "1" if readonly else "0"
    env["APS_AGENT_ACTOR"] = actor
    home = os.getenv("APS_OPENCODE_DATA_HOME", "").strip()
    if home:
        env["XDG_DATA_HOME"] = os.path.join(home, "data")
        env["XDG_CONFIG_HOME"] = os.path.join(home, "config")
        env["XDG_STATE_HOME"] = os.path.join(home, "state")
        env["XDG_CACHE_HOME"] = os.path.join(home, "cache")
    return env


_run_env = run_env  # 兼容旧引用


def _tool_event(part: dict) -> dict:
    """把 opencode 的 tool part 归一化成一次「已完成」的工具事件。"""
    state = part.get("state") or {}
    name = normalize_tool_name(part.get("tool") or "")
    ok = state.get("status") == "completed"
    summary = ""
    output = state.get("output")
    if isinstance(output, str) and output.strip():
        try:
            summary = tool_summary(name, json.loads(output))
        except Exception:
            summary = output.strip().splitlines()[0][:60] if output.strip() else ""
    if not summary:
        summary = str(state.get("title") or state.get("error") or "")[:60]
    timing = state.get("time") or {}
    ms = 0
    if isinstance(timing.get("start"), (int, float)) and isinstance(timing.get("end"), (int, float)):
        ms = max(0, int(timing["end"] - timing["start"]))
    return {
        "type": "tool", "name": name, "label": tool_label(name),
        "args": state.get("input") or {}, "state": "done", "ok": ok, "ms": ms, "summary": summary,
    }


def _cli_stream(message: str, session_id: str | None = None, model: str | None = None,
                timeout: int = 300, readonly: bool = True, actor: str = "") -> Iterator[dict]:
    """CLI 子进程：边读 NDJSON 边 yield 事件（片段级流式）。"""
    opencode_gen.write_project_files()  # 确保 opencode.json 与当前模型/配置一致

    args = [command(), "run", "--format", "json", "--pure"]
    if model:
        args += ["--model", model]
    if session_id:
        args += ["--session", session_id]
    args.append(message)

    try:
        # stdin 必须接 DEVNULL：opencode 在非 TTY 下会把 stdin 内容追加到消息里，不关会一直等输入
        proc = subprocess.Popen(
            args, cwd=str(ROOT), env=run_env(readonly=readonly, actor=actor), stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace", bufsize=1,
        )
    except Exception as exc:  # noqa: BLE001
        yield {"type": "error", "engine": "opencode", "session_id": session_id,
               "message": f"opencode 启动失败：{exc}"}
        return

    queue: Queue[tuple[str, str | None]] = Queue()

    def _pump(stream, tag: str) -> None:
        try:
            for line in stream:
                queue.put((tag, line))
        except Exception:  # noqa: BLE001 管道被关闭
            pass
        finally:
            queue.put((tag, None))

    threads = [
        threading.Thread(target=_pump, args=(proc.stdout, "out"), daemon=True),
        threading.Thread(target=_pump, args=(proc.stderr, "err"), daemon=True),
    ]
    for t in threads:
        t.start()

    started = time.time()
    last_beat = started
    sid = session_id
    parts: dict[str, str] = {}
    order: list[str] = []
    errors: list[str] = []
    stderr_tail: list[str] = []
    tool_count = 0
    open_streams = len(threads)

    try:
        while open_streams:
            try:
                tag, line = queue.get(timeout=5)
            except Empty:
                now = time.time()
                if now - started > timeout:
                    yield {"type": "error", "engine": "opencode", "session_id": sid,
                           "message": f"opencode 执行超时（>{timeout}s）"}
                    return
                if now - last_beat > 15:  # 心跳：让前端知道还在跑，也避免代理掐断长连接
                    last_beat = now
                    yield {"type": "status", "phase": "heartbeat", "seconds": int(now - started)}
                continue
            if line is None:
                open_streams -= 1
                continue
            if tag == "err":
                if line.strip():
                    stderr_tail.append(line.strip())
                    stderr_tail = stderr_tail[-5:]
                continue

            line = line.strip()
            if not line:
                continue
            try:
                evt = json.loads(line)
            except Exception:
                continue
            sid = evt.get("sessionID") or sid
            kind = evt.get("type")
            part = evt.get("part") or {}

            if kind == "text":
                pid = part.get("id") or "text"
                text = part.get("text") or ""
                prev = parts.get(pid, "")
                delta = text[len(prev):] if text.startswith(prev) else text
                if pid not in parts:
                    order.append(pid)
                parts[pid] = text
                if delta:
                    yield {"type": "delta", "text": delta}
            elif kind == "reasoning":
                text = (part.get("text") or "").strip()
                if text:
                    yield {"type": "reasoning", "text": text}
            elif kind == "tool_use":
                tool_count += 1
                yield _tool_event(part)
            elif kind == "step_start":
                yield {"type": "status", "phase": "thinking"}
            elif kind == "error":
                err = evt.get("error") or {}
                data = err.get("data") or {}
                errors.append(data.get("message") or err.get("message") or "未知错误")
    finally:
        if proc.poll() is None:
            proc.kill()
        try:
            proc.wait(timeout=5)
        except Exception:  # noqa: BLE001
            pass
        for stream in (proc.stdout, proc.stderr):
            try:
                stream.close()
            except Exception:  # noqa: BLE001
                pass

    reply = "\n\n".join(parts[pid].strip() for pid in order if parts[pid].strip())
    if reply:
        yield {"type": "done", "ok": True, "reply": reply, "session_id": sid, "engine": "opencode",
               "tool_calls": tool_count, "seconds": round(time.time() - started, 2)}
        return
    if errors:
        message = f"opencode 报错：{errors[0]}"
    else:
        message = stderr_tail[-1] if stderr_tail else "opencode 未返回内容"
    yield {"type": "error", "engine": "opencode", "session_id": sid, "message": message}


def chat_stream(message: str, session_id: str | None = None, model: str | None = None,
                timeout: int = 300, readonly: bool = True, actor: str = "") -> Iterator[dict]:
    """驱动 opencode 回答一条消息，逐事件 yield（事件协议见 events.py）。

    readonly=True 时只给 opencode 只读工具（经 APS_AGENT_READONLY 注入 MCP 桥接）。
    优先走服务端事件流（token 级增量）；拉不起服务端时回退到 CLI 子进程（片段级）。
    """
    if not actor.strip() and os.getenv("APS_CLI_USERNAME", "").strip():
        actor = os.getenv("APS_CLI_USERNAME", "").strip()
    if not actor.strip():
        yield {"type": "error", "engine": "opencode", "session_id": session_id,
               "message": "opencode 需要已认证的 APS 操作人，拒绝匿名调用"}
        return
    if not available():
        yield {"type": "error", "engine": "opencode", "session_id": session_id,
               "message": "未找到 opencode，请先安装（npm i -g opencode-ai）或在配置页指定可执行文件。"}
        return

    from . import opencode_http

    try:
        base, restarted = opencode_http.ensure_server(readonly=readonly, actor=actor)
    except Exception as exc:  # noqa: BLE001
        log.warning("opencode 服务端不可用，回退 CLI：%s", exc)
        yield {"type": "status", "phase": "fallback",
               "message": f"opencode 服务端不可用（{exc}），改用 CLI 片段级流式"}
        yield from _cli_stream(message, session_id=session_id, model=model, timeout=timeout, readonly=readonly,
                               actor=actor)
        return

    if restarted and session_id:
        # 兼容显式重建服务端的旧会话；身份×模式已分进程，普通切换不会触发此分支。
        yield {"type": "status", "phase": "session-reset",
               "message": "权限模式已切换，扩展引擎会话已重开"}
        session_id = None

    yield from opencode_http.chat_stream(message, session_id=session_id, timeout=timeout, base=base)


def chat(message: str, session_id: str | None = None, model: str | None = None,
         timeout: int = 300, actor: str = "", readonly: bool = True) -> dict:
    """驱动 opencode 回答一条消息；返回 {reply, session_id, ok}（一次性接口）。"""
    reply = ""
    sid = session_id
    error = ""
    for event in chat_stream(message, session_id=session_id, model=model, timeout=timeout,
                             actor=actor, readonly=readonly):
        kind = event["type"]
        if kind == "delta":
            reply += event["text"]
        elif kind == "session":
            sid = event.get("session_id") or sid
        elif kind == "done":
            sid = event.get("session_id") or sid
            return {"reply": event.get("reply") or reply.strip(), "session_id": sid, "ok": True}
        elif kind == "error":
            error = event["message"]
            sid = event.get("session_id") or sid
    return {"reply": error or "opencode 未返回内容", "session_id": sid, "ok": False}
