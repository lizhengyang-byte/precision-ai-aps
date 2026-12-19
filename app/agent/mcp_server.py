"""MCP 桥接：把工具注册表暴露为 Model Context Protocol 服务器，供 opencode 调用。

运行（stdio，opencode 本地 MCP 用）：
    python -m app.agent.mcp_server

环境变量 APS_AGENT_READONLY=1 时为只读模式：只列出、只允许只读工具。

针对 mcp 2.x 低层 API：Server 构造时注入 on_list_tools / on_call_tool 回调，
直接复用 tools.py 的 JSON Schema 作为 input_schema，保证与本地智能体循环一致。
"""
from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path

# 保证 `python -m app.agent.mcp_server` 从任意 cwd 都能导入 app 包
ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import mcp.types as types  # noqa: E402
from mcp.server import Server  # noqa: E402

from ..database import SessionLocal, init_db  # noqa: E402
from ..models_ext import User  # noqa: E402
from .tools import TOOL_MAP, TOOLS, execute_tool  # noqa: E402

log = logging.getLogger("aps.mcp")


def readonly() -> bool:
    """只读模式：由 opencode 客户端注入 APS_AGENT_READONLY=1 时只暴露只读工具。"""
    return os.getenv("APS_AGENT_READONLY", "") == "1"


async def _list_tools(ctx, params) -> types.ListToolsResult:
    allow_write = not readonly()
    return types.ListToolsResult(
        tools=[
            types.Tool(name=t.name, description=t.description, input_schema=t.parameters)
            for t in TOOLS
            if t.enabled() and (allow_write or t.read_only)
        ]
    )


async def _call_tool(ctx, params: types.CallToolRequestParams) -> types.CallToolResult:
    name = params.name
    arguments = params.arguments or {}
    if name not in TOOL_MAP:
        return types.CallToolResult(
            is_error=True,
            content=[types.TextContent(type="text", text=json.dumps({"error": f"未知工具 {name}"}, ensure_ascii=False))],
        )
    db = SessionLocal()
    try:
        username = os.getenv("APS_AGENT_ACTOR", "").strip()
        user = db.query(User).filter(User.username == username, User.active.is_(True)).first()
        if user is None:
            return types.CallToolResult(
                is_error=True,
                content=[types.TextContent(type="text", text=json.dumps(
                    {"error": "MCP 操作人未认证或已停用，拒绝执行"}, ensure_ascii=False))],
            )
        result = execute_tool(name, db, arguments, allow_write=not readonly(), user=user)
    finally:
        db.close()
    return types.CallToolResult(
        content=[types.TextContent(type="text", text=json.dumps(result, ensure_ascii=False, default=str))],
        is_error=isinstance(result, dict) and bool(result.get("error")),
    )


def build_server() -> Server:
    return Server(
        "aps-scheduler",
        version="1.0.0",
        instructions="精密加工排产与进度管控系统工具集：排产/主数据/交期/预警/报工/产能/OEE/派工。",
        on_list_tools=_list_tools,
        on_call_tool=_call_tool,
    )


def main() -> None:
    import anyio
    from mcp.server.stdio import stdio_server

    init_db()  # 仅确保表结构存在；MCP 子进程绝不自动灌演示数据。

    server = build_server()

    async def run() -> None:
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream, server.create_initialization_options())

    try:
        anyio.run(run)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
