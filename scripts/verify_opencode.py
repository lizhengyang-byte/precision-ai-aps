"""本地、无外部模型的 opencode → MCP 真实链路验收。

使用独立 SQLite 测试库、虚拟口令与本地 OpenAI 兼容服务；不读取或发送真实 API 密钥。
该服务只负责确定性地要求两个只读工具并返回它们的摘要，不是模型仿真测试替代品。
运行：python -I scripts/verify_opencode.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def chunks(content: str | None = None, tool_name: str | None = None, arguments: dict | None = None) -> list[dict]:
    result = []
    if tool_name:
        result.append({"index": 0, "delta": {"role": "assistant", "tool_calls": [{
            "index": 0, "id": f"call_{tool_name}", "type": "function",
            "function": {"name": tool_name, "arguments": json.dumps(arguments or {})},
        }]}, "finish_reason": None})
    elif content:
        result.append({"index": 0, "delta": {"role": "assistant", "content": content}, "finish_reason": None})
    result.append({"index": 0, "delta": {}, "finish_reason": "tool_calls" if tool_name else "stop"})
    return result


def envelope(model: str, choices: list[dict]) -> dict:
    return {"id": "chatcmpl-local-verification", "object": "chat.completion.chunk", "created": 0,
            "model": model, "choices": choices}


class Handler(BaseHTTPRequestHandler):
    calls: list[dict] = []

    def log_message(self, *_args) -> None:
        return

    def do_POST(self) -> None:  # noqa: N802
        if not self.path.endswith("/chat/completions"):
            self.send_response(404)
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", "0"))
        request = json.loads(self.rfile.read(length) or b"{}")
        messages = request.get("messages", [])
        tools = request.get("tools", [])
        available = {t.get("function", {}).get("name") for t in tools}
        self.calls.append({"tools": sorted(available), "messages": messages})
        # 标题生成没有业务工具，直接完成，避免污染主会话的请求计数。
        if not tools:
            selected = chunks(content="本地只读验收")
        elif not any(m.get("role") == "tool" for m in messages):
            selected = chunks(tool_name="aps_get_kpi")
        elif sum(m.get("role") == "tool" for m in messages) == 1:
            selected = chunks(tool_name="aps_search_documents", arguments={"query": "冻结", "limit": 2})
        else:
            selected = chunks(content="已通过 MCP 查询 KPI 和受控文档，均为只读工具。")
        payload = "".join(f"data: {json.dumps(envelope('local-test-model', [c]))}\n\n" for c in selected)
        payload += "data: [DONE]\n\n"
        encoded = payload.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(prefix="aps-opencode-", dir=ROOT / "data") as temp:
            temp_path = Path(temp)
            env = os.environ.copy()
            env.update({
                "DATABASE_URL": f"sqlite:///{(temp_path / 'verification.db').as_posix()}",
                "APS_AI_CONFIG": str(temp_path / "ai-config.json"),
                "AUTH_SECRET": "local-opencode-verification-only",
                "ADMIN_PASSWORD": "LocalOnly@123",
                "APS_LLM_API_KEY": "local-test-key",
                "APS_LLM_BASE_URL": f"http://127.0.0.1:{server.server_port}/v1",
                "APS_LLM_MODEL": "local-test-model",
                "APS_OPENCODE_DATA_HOME": str(temp_path / "opencode-home"),
                "APS_AGENT_READONLY": "1",
                "APS_AGENT_ACTOR": "admin",
                "XDG_CONFIG_HOME": str(temp_path / "config"),
                "PYTHONPATH": str(ROOT),
            })
            (temp_path / "ai-config.json").write_text(json.dumps({
                "llm": {"base_url": f"http://127.0.0.1:{server.server_port}/v1", "api_key": "local-test-key",
                        "model": "local-test-model", "temperature": 0, "timeout": 30},
                "opencode": {"enabled": True, "command": "opencode"},
            }), encoding="utf-8")
            subprocess.run([sys.executable, "-I", "-c", (
                "import sys; sys.path.insert(0, " + repr(str(ROOT)) + "); "
                "from app.database import init_db; from app.security import bootstrap_admin; "
                "from app.database import SessionLocal; init_db(); bootstrap_admin(SessionLocal())"
            )], cwd=ROOT, env=env, check=True, timeout=30)
            subprocess.run([sys.executable, "-c", (
                "from pathlib import Path; import sys; "
                "from app.agent.opencode_gen import write_project_files; write_project_files(Path(sys.argv[1]))"
            ), str(temp_path / "opencode-project")], cwd=ROOT, env=env, check=True, timeout=30)
            project = temp_path / "opencode-project"
            command = ["opencode", "run", "--format", "json", "--pure", "--print-logs", "--log-level", "ERROR",
                       "--dir", str(project), "--model", "aps/local-test-model",
                       "请查询当前 KPI，并检索受控文档中的冻结规则；只做只读查询，最后给出简短结论。"]
            proc = subprocess.run(command, cwd=project, env=env, stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
            events = []
            for line in proc.stdout.splitlines():
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                events.append({"type": event.get("type"), "tool": (event.get("part") or {}).get("tool"),
                               "error": (event.get("error") or {}).get("data", {}).get("message"),
                               "status": ((event.get("part") or {}).get("state") or {}).get("status")})
            tool_calls = [e for e in events if e.get("type") == "tool_use"]
            print(json.dumps({"returncode": proc.returncode, "tools": tool_calls}, ensure_ascii=False, indent=2))
            if proc.returncode:
                print(proc.stderr[-2000:])
                raise SystemExit(1)
            tools = [e.get("tool") for e in tool_calls]
            if "aps_get_kpi" not in tools or "aps_search_documents" not in tools:
                raise SystemExit(f"未通过真实 MCP 调用预期工具：{tools}; stderr={proc.stderr[-1000:]}")
            if any(t and not t.startswith("aps_") for t in tools):
                raise SystemExit(f"出现了 APS 域外工具：{tools}")
            if not any(e.get("type") == "text" for e in events):
                raise SystemExit("opencode 未生成最终回复")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
