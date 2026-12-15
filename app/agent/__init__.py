"""数智员工：把排产系统能力封装为可被 LLM / CLI / opencode 调用的工具与智能体循环。

- tools.py       工具注册表（单一事实源）
- loop.py        本地智能体循环（OpenAI 工具调用协议，无需 opencode）
- mcp_server.py  MCP 桥接（把工具暴露给 opencode，stdio 传输）
- opencode_gen.py 生成 opencode.json / AGENTS.md 工程文件
"""
from .loop import run_agent
from .tools import TOOLS, execute_tool, tool_schemas

__all__ = ["TOOLS", "execute_tool", "tool_schemas", "run_agent"]
