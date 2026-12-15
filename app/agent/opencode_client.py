"""opencode 客户端：以子进程方式驱动 opencode 作为数智员工引擎（替代原生智能体循环）。

每条消息执行 `opencode run --auto --format json [--session <id>] <message>`，
解析 NDJSON 事件流，抽取 assistant 文本与 sessionID，实现多轮会话连续。

- type=text 事件：part.text 为助手回复片段（累加得到完整回复）；
- type=error 事件：error.data.message 为错误信息；
- 每条事件都带 sessionID，据此续接会话。
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from ..ai.config_store import get_config, resolve_llm
from . import opencode_gen

ROOT = opencode_gen.ROOT


def command() -> str:
    return (get_config().get("opencode", {}).get("command")) or "opencode"


def available() -> bool:
    return shutil.which(command()) is not None


def _run_env() -> dict:
    """把配置页/CLI 里的 LLM 连接参数以环境变量注入 opencode。"""
    llm = resolve_llm()
    env = os.environ.copy()
    env["APS_LLM_API_KEY"] = llm["api_key"]
    env["APS_LLM_BASE_URL"] = llm["base_url"]
    env["APS_LLM_MODEL"] = llm["model"]
    return env


def _parse(ndjson: str) -> tuple[str, str | None, list[str]]:
    """解析 opencode NDJSON 事件流，返回 (回复文本, sessionID, 错误列表)。"""
    texts: list[str] = []
    errors: list[str] = []
    sid: str | None = None
    for line in ndjson.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            evt = json.loads(line)
        except Exception:
            continue
        sid = evt.get("sessionID") or sid
        kind = evt.get("type")
        if kind == "text":
            texts.append((evt.get("part") or {}).get("text") or "")
        elif kind == "error":
            err = evt.get("error") or {}
            data = err.get("data") or {}
            errors.append(data.get("message") or err.get("message") or "未知错误")
    return "".join(texts).strip(), sid, errors


def chat(message: str, session_id: str | None = None, model: str | None = None,
         timeout: int = 300) -> dict:
    """驱动 opencode 回答一条消息；返回 {reply, session_id, ok}。"""
    if not available():
        return {"reply": "未找到 opencode，请先安装（npm i -g opencode-ai）或在配置页指定可执行文件。",
                "session_id": session_id, "ok": False}

    opencode_gen.write_project_files()  # 确保 opencode.json 与当前模型/配置一致

    args = [command(), "run", "--auto", "--format", "json"]
    if model:
        args += ["--model", model]
    if session_id:
        args += ["--session", session_id]
    args.append(message)

    try:
        proc = subprocess.run(args, cwd=str(ROOT), env=_run_env(),
                              capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"reply": f"opencode 执行超时（>{timeout}s）", "session_id": session_id, "ok": False}

    reply, sid, errors = _parse(proc.stdout or "")
    if reply:
        return {"reply": reply, "session_id": sid or session_id, "ok": True}
    if errors:
        return {"reply": f"opencode 报错：{errors[0]}", "session_id": sid or session_id, "ok": False}
    tail = (proc.stderr or "").strip().splitlines()
    return {"reply": tail[-1] if tail else "opencode 未返回内容", "session_id": sid or session_id, "ok": False}
