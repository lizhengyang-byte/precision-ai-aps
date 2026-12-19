"""opencode 服务端客户端：token 级流式对话。

opencode CLI 的 `run --format json` 只在文本片段**结束**时发事件（片段级流式）；
要拿到 token 级增量，改用它自带的无头服务 `opencode serve` 的 HTTP API：

| 方法 | 路径 | 作用 |
| --- | --- | --- |
| POST | /session | 新建会话 |
| POST | /session/{id}/message | 发送提示词（阻塞到本轮结束，返回完整消息） |
| GET | /event | SSE 事件流：`message.part.delta` 即 token 级增量 |
| POST | /permission/{id}/reply | 仅对白名单 APS MCP 工具放行一次，其余权限拒绝 |
| POST | /session/{id}/abort | 超时或客户端断开时中止本轮 |

服务端进程按「账号 × 权限模式」复用（懒启动、挂了自动重拉），事件按 sessionID 过滤，因此并发会话互不干扰。
所有请求都走 `trust_env=False`，避免本机代理把 localhost 请求转走。
"""
from __future__ import annotations

import atexit
import json
import logging
import socket
import subprocess
import threading
import time
from collections.abc import Iterator
from queue import Empty, Queue

import httpx

from . import opencode_client, opencode_gen
from .events import normalize_tool_name, tool_label, tool_summary

log = logging.getLogger("aps.opencode")

ROOT = opencode_gen.ROOT
DENIED_PERMISSIONS = {"bash", "edit", "write", "webfetch", "external_directory", "question"}

_lock = threading.Lock()
# 每个身份×权限模式独立进程：绝不因另一个用户切换模式而重启正在执行的会话。
_servers: dict[tuple[str, bool], dict] = {}


# ---------------------------------------------------------------- 服务端进程

def _free_port() -> int:
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def _alive(proc: subprocess.Popen | None) -> bool:
    return proc is not None and proc.poll() is None


def _stop_entry(entry: dict) -> None:
    proc = entry.get("proc")
    if _alive(proc):
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:  # noqa: BLE001
            proc.kill()
    entry.update(proc=None, base="")


def _stop_locked() -> None:
    for entry in _servers.values():
        _stop_entry(entry)
    _servers.clear()


def ensure_server(timeout: float = 90.0, readonly: bool = True, actor: str = "") -> tuple[str, bool]:
    """确保该账号与权限模式的服务端在跑；每个 (actor, readonly) 进程相互独立。"""
    if not actor.strip():
        raise RuntimeError("opencode 需要已认证的 APS 操作人")
    key = (actor.strip(), readonly)
    with _lock:
        entry = _servers.get(key)
        if entry and _alive(entry.get("proc")) and entry.get("base"):
            return entry["base"], False

        opencode_gen.write_project_files()  # 确保 opencode.json 与当前模型/配置一致
        port = _free_port()
        proc = subprocess.Popen(
            [opencode_client.command(), "serve", "--port", str(port), "--hostname", "127.0.0.1", "--pure"],
            cwd=str(ROOT), env=opencode_client.run_env(readonly=readonly, actor=actor),
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        base = f"http://127.0.0.1:{port}"
        deadline = time.time() + timeout
        ready = False
        with httpx.Client(timeout=3, trust_env=False) as client:
            while time.time() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError(f"opencode 服务端启动即退出（exit={proc.returncode}）")
                try:
                    if client.get(f"{base}/session").status_code < 500:
                        ready = True
                        break
                except Exception:
                    pass
                time.sleep(0.5)
        if not ready:
            proc.kill()
            raise RuntimeError(f"opencode 服务端 {timeout:.0f}s 内未就绪")
        _servers[key] = {"proc": proc, "base": base, "readonly": readonly, "actor": actor}
        log.info("opencode 服务端已启动：%s actor=%s readonly=%s", base, actor, readonly)
        return base, False


def stop_server() -> None:
    with _lock:
        _stop_locked()


atexit.register(stop_server)


# ---------------------------------------------------------------- 事件归一化

class StreamState:
    """把 opencode 的事件流归一化成统一事件（纯逻辑，可单测）。

    - `message.part.updated` 给出片段类型（text / reasoning / tool）与工具状态；
    - `message.part.delta` 给出 token 级增量（field=text），按 partID 归到对应片段；
    - 只输出助手消息的片段，用户消息与 step/patch 片段忽略。
    """

    def __init__(self, session_id: str) -> None:
        self.session_id = session_id
        self.roles: dict[str, str] = {}
        self.parts: dict[str, dict] = {}
        self.order: list[str] = []
        self.tool_state: dict[str, str] = {}
        self.tool_count = 0
        self.errors: list[str] = []

    def _mine(self, props: dict) -> bool:
        if props.get("sessionID") == self.session_id:
            return True
        part = props.get("part") or {}
        return part.get("sessionID") == self.session_id

    def _is_assistant(self, message_id: str | None) -> bool:
        """用户消息的片段不输出；角色尚未到达时先不输出，避免泄漏同会话用户内容。"""
        return self.roles.get(message_id or "") != "user"

    def feed(self, evt: dict) -> list[dict]:
        kind = evt.get("type")
        props = evt.get("properties") or {}
        out: list[dict] = []

        if kind == "message.updated":
            info = props.get("info") or {}
            sid = info.get("sessionID") or props.get("sessionID")
            if sid == self.session_id and info.get("id"):
                self.roles[info["id"]] = info.get("role") or ""

        elif kind == "message.part.updated":
            part = props.get("part") or {}
            if part.get("sessionID") != self.session_id:
                return out
            pid = part.get("id") or ""
            ptype = part.get("type")
            entry = self.parts.setdefault(pid, {"type": ptype, "messageID": part.get("messageID"),
                                               "text": "", "streamed": "", "has_delta": False})
            entry["type"] = ptype
            if ptype == "tool":
                out.extend(self._tool(pid, part))
            elif ptype in ("text", "reasoning"):
                entry["text"] = part.get("text") or entry["text"]
                if pid not in self.order and self._is_assistant(entry["messageID"]):
                    self.order.append(pid)

        elif kind == "message.part.delta":
            if not self._mine(props) or props.get("field") != "text":
                return out
            entry = self.parts.get(props.get("partID") or "")
            if not entry or not self._is_assistant(entry["messageID"]):
                return out
            delta = props.get("delta") or ""
            if not delta:
                return out
            entry["streamed"] += delta
            entry["has_delta"] = True
            if entry["type"] == "reasoning":
                out.append({"type": "reasoning", "text": delta})
            elif entry["type"] == "text":
                out.append({"type": "delta", "text": delta})

        elif kind == "session.error":
            if props.get("sessionID") == self.session_id:
                err = props.get("error") or {}
                data = err.get("data") if isinstance(err, dict) else {}
                message = (data or {}).get("message") or (err.get("name") if isinstance(err, dict) else "") or "未知错误"
                self.errors.append(str(message))

        return out

    def _tool(self, pid: str, part: dict) -> list[dict]:
        state = part.get("state") or {}
        status = state.get("status") or ""
        name = normalize_tool_name(part.get("tool") or "")
        prev = self.tool_state.get(pid)
        if status in ("pending", "running"):
            if prev == "running":
                return []
            self.tool_state[pid] = "running"
            self.tool_count += 1
            return [{"type": "tool", "name": name, "label": tool_label(name),
                     "args": state.get("input") or {}, "state": "running"}]
        if status not in ("completed", "error"):
            return []
        self.tool_state[pid] = status
        summary = ""
        output = state.get("output")
        if isinstance(output, str) and output.strip():
            try:
                summary = tool_summary(name, json.loads(output))
            except Exception:  # noqa: BLE001
                summary = output.strip().splitlines()[0][:60]
        if not summary:
            summary = str(state.get("title") or state.get("error") or "")[:60]
        timing = state.get("time") or {}
        ms = 0
        if isinstance(timing.get("start"), (int, float)) and isinstance(timing.get("end"), (int, float)):
            ms = max(0, int(timing["end"] - timing["start"]))
        return [{"type": "tool", "name": name, "label": tool_label(name), "args": state.get("input") or {},
                 "state": "done", "ok": status == "completed", "ms": ms, "summary": summary}]

    def reply(self) -> str:
        """助手正文：优先用增量拼接（与前端所见一致），没有增量时用片段快照兜底。"""
        chunks = []
        for pid in self.order:
            entry = self.parts.get(pid) or {}
            if entry.get("type") != "text":
                continue
            if entry.get("has_delta"):
                text = entry.get("streamed") or ""
            elif self.roles.get(entry.get("messageID")) == "assistant":
                text = entry.get("text") or ""  # 角色明确是助手才用快照，避免把用户提问拼进回复
            else:
                text = ""
            text = text.strip()
            if text:
                chunks.append(text)
        return "\n\n".join(chunks)


# ---------------------------------------------------------------- 对话

def _post(base: str, path: str, payload: dict, timeout: float) -> httpx.Response:
    with httpx.Client(timeout=timeout, trust_env=False) as client:
        return client.post(f"{base}{path}", json=payload)


def _new_session(base: str, title: str) -> str:
    resp = _post(base, "/session", {"title": title[:60]}, 30)
    resp.raise_for_status()
    return resp.json()["id"]


def _reply_permission(base: str, request_id: str, permission: str) -> None:
    """只放行 APS 域工具，shell、文件编辑、网页访问及未知权限一律拒绝。"""
    reply = "once" if permission.startswith("aps_") and permission not in DENIED_PERMISSIONS else "reject"
    try:
        _post(base, f"/permission/{request_id}/reply", {"reply": reply}, 10)
    except Exception as exc:  # noqa: BLE001
        log.warning("权限拒绝回执失败：%s", exc)


def chat_stream(message: str, session_id: str | None = None, timeout: float = 300.0,
                base: str | None = None) -> Iterator[dict]:
    """通过 opencode 服务端跑一轮对话，逐事件 yield（事件协议见 events.py）。

    base 由调用方经 ensure_server(readonly=...) 取得（权限模式在进程启动时确定）；
    不传则按当前权限模式确保服务端在跑。
    """
    if not base:
        base, _ = ensure_server()
    sid = session_id
    if not sid:
        sid = _new_session(base, message)
    yield {"type": "session", "session_id": sid, "engine": "opencode"}

    queue: Queue = Queue()
    stop = threading.Event()
    state = StreamState(sid)
    result: dict = {}

    def _reader() -> None:
        try:
            with httpx.Client(timeout=None, trust_env=False) as client:
                with client.stream("GET", f"{base}/event") as resp:
                    for line in resp.iter_lines():
                        if stop.is_set():
                            return
                        if not line.startswith("data:"):
                            continue
                        try:
                            queue.put(json.loads(line[5:].strip()))
                        except Exception:  # noqa: BLE001
                            continue
        except Exception as exc:  # noqa: BLE001
            queue.put({"type": "_reader_error", "message": f"{type(exc).__name__}: {exc}"})

    def _prompt() -> None:
        try:
            resp = _post(base, f"/session/{sid}/message",
                         {"parts": [{"type": "text", "text": message}]}, timeout)
            if resp.status_code == 404 and session_id:  # 会话随服务端重启丢失：重建后重试一次
                new_sid = _new_session(base, message)
                state.session_id = new_sid
                result["session_id"] = new_sid
                resp = _post(base, f"/session/{new_sid}/message",
                             {"parts": [{"type": "text", "text": message}]}, timeout)
            result["status"] = resp.status_code
            if resp.status_code >= 400:
                result["error"] = f"opencode 返回 {resp.status_code}：{resp.text[:200]}"
        except Exception as exc:  # noqa: BLE001
            result["error"] = f"{type(exc).__name__}: {exc}"
        finally:
            queue.put({"type": "_prompt_done"})

    threading.Thread(target=_reader, daemon=True).start()
    time.sleep(0.3)  # 先订阅事件，再发提示词，避免漏掉开头增量
    threading.Thread(target=_prompt, daemon=True).start()

    started = time.time()
    last_beat = started
    finished = False
    try:
        while True:
            try:
                evt = queue.get(timeout=2)
            except Empty:
                now = time.time()
                if now - started > timeout:
                    yield {"type": "error", "engine": "opencode", "session_id": sid,
                           "message": f"opencode 执行超时（>{timeout:.0f}s）"}
                    return
                if now - last_beat > 15:
                    last_beat = now
                    yield {"type": "status", "phase": "heartbeat", "seconds": int(now - started)}
                continue

            kind = evt.get("type")
            if kind == "_prompt_done":
                finished = True
                break
            if kind == "_reader_error":
                log.warning("opencode 事件流中断：%s", evt.get("message"))
                continue
            if kind == "permission.asked":
                props = evt.get("properties") or {}
                if props.get("sessionID") == state.session_id and props.get("id"):
                    _reply_permission(base, props["id"], props.get("permission") or "")
                continue

            for event in state.feed(evt):
                yield event

        # 提示词已返回：把队列里尾随的事件收干净（最多再等 3 秒）
        deadline = time.time() + 3
        while time.time() < deadline:
            try:
                evt = queue.get(timeout=0.4)
            except Empty:
                if queue.empty():
                    break
                continue
            if evt.get("type") in ("_prompt_done", "_reader_error"):
                continue
            if evt.get("type") == "permission.asked":
                continue
            for event in state.feed(evt):
                yield event

        sid = result.get("session_id") or state.session_id
        reply = state.reply()
        if reply:
            yield {"type": "done", "ok": True, "reply": reply, "session_id": sid, "engine": "opencode",
                   "tool_calls": state.tool_count, "seconds": round(time.time() - started, 2)}
            return
        if state.errors:
            message_text = f"opencode 报错：{state.errors[0]}"
        else:
            message_text = result.get("error") or "opencode 未返回内容"
        yield {"type": "error", "engine": "opencode", "session_id": sid, "message": message_text}
    finally:
        stop.set()
        if not finished:  # 客户端断开或超时：中止服务端本轮生成
            try:
                _post(base, f"/session/{state.session_id}/abort", {}, 5)
            except Exception:  # noqa: BLE001
                pass
