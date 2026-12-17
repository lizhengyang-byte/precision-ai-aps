"""生产化扩展模型：账号、审计、计划审批、数智员工会话与自动巡检。

与核心排产模型分表存放，避免业务表膨胀；启动时由 init_db 统一建表。
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, Index, Integer, String, Text

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    full_name = Column(String(64), default="")
    role = Column(String(16), default="viewer", nullable=False)  # admin / planner / operator / viewer
    password_hash = Column(String(255), nullable=False)
    active = Column(Boolean, default=True, nullable=False)
    must_change_password = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    last_login = Column(DateTime, nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = (Index("ix_audit_created", "created_at"),)

    id = Column(Integer, primary_key=True)
    actor = Column(String(64), default="system")
    role = Column(String(16), default="")
    action = Column(String(48), nullable=False, index=True)
    target = Column(String(64), default="")
    detail = Column(JSON, default=dict)
    ip = Column(String(64), default="")
    created_at = Column(DateTime, default=datetime.now, nullable=False)


class PlanApproval(Base):
    __tablename__ = "plan_approvals"
    __table_args__ = (Index("ix_approval_version", "version_id"),)

    id = Column(Integer, primary_key=True)
    version_id = Column(Integer, nullable=False)
    status = Column(String(16), nullable=False)  # submitted / approved / published / rejected / rolled_back
    actor = Column(String(64), default="")
    note = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.now, nullable=False)


class ChatSession(Base):
    """数智员工会话（历史记录）：一次连续对话一行。"""

    __tablename__ = "chat_sessions"
    __table_args__ = (Index("ix_chat_session_user", "username", "updated_at"),)

    id = Column(Integer, primary_key=True)
    username = Column(String(64), default="", index=True)
    title = Column(String(120), default="")
    engine = Column(String(24), default="")  # local / opencode / rules
    agent_session_id = Column(String(64), default="")  # 外部引擎的会话号，用于多轮续接
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, nullable=False)


class ChatMessage(Base):
    """会话内的一条消息：用户提问或助手回复（含推理链、工具调用与错误）。"""

    __tablename__ = "chat_messages"
    __table_args__ = (Index("ix_chat_message_session", "session_id", "id"),)

    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, nullable=False)
    role = Column(String(16), nullable=False)  # user / assistant
    content = Column(Text, default="")
    reasoning = Column(Text, default="")
    tools = Column(JSON, default=list)  # [{name,label,state,ok,ms,summary,args}]
    error = Column(Text, default="")
    engine = Column(String(24), default="")
    seconds = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now, nullable=False)


class AgentAutomation(Base):
    """自动巡检任务：到点跑一个只读工具并留下摘要（不调大模型）。按账号隔离。"""

    __tablename__ = "agent_automations"
    __table_args__ = (Index("ix_agent_automation_due", "enabled", "next_run_at"),)

    id = Column(Integer, primary_key=True)
    username = Column(String(64), default="", index=True)
    name = Column(String(80), default="")
    kind = Column(String(32), nullable=False)  # 见 app/agent/automation.py 的 KINDS
    time_of_day = Column(String(5), default="08:00")  # HH:MM（本地时间）
    weekdays = Column(JSON, default=list)  # 0=周一 … 6=周日；空列表表示每天
    enabled = Column(Boolean, default=True, nullable=False)
    next_run_at = Column(DateTime, nullable=True)
    last_run_at = Column(DateTime, nullable=True)
    last_status = Column(String(16), default="")  # ok / error
    last_summary = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, nullable=False)


class AgentAutomationRun(Base):
    """一次巡检运行记录：触发方式、状态、结论与结构化摘要卡。"""

    __tablename__ = "agent_automation_runs"
    __table_args__ = (Index("ix_agent_automation_run", "automation_id", "id"),)

    id = Column(Integer, primary_key=True)
    automation_id = Column(Integer, nullable=False)
    ran_at = Column(DateTime, default=datetime.now, nullable=False)
    trigger = Column(String(16), default="schedule")  # schedule / manual
    status = Column(String(16), default="ok")  # ok / error
    summary = Column(Text, default="")
    digest = Column(JSON, default=dict)


class AgentSkill(Base):
    """数智员工技能库：一段可复用方法/流程，由数智员工自主新建或用户导入。

    全局共享（车间所有会话可见），注入到内置智能体循环的系统提示里。
    """

    __tablename__ = "agent_skills"
    __table_args__ = (Index("ix_agent_skill_name", "name"),)

    id = Column(Integer, primary_key=True)
    name = Column(String(64), nullable=False)  # 唯一标识 slug（全局唯一）
    title = Column(String(120), default="")  # 展示名
    description = Column(Text, default="")  # 何时用、做什么（给模型的目录）
    instructions = Column(Text, default="")  # 执行指引：具体步骤/方法/输出格式
    category = Column(String(32), default="通用")
    source = Column(String(16), default="created")  # created(自主新建) / imported(导入)
    enabled = Column(Boolean, default=True, nullable=False)
    created_by = Column(String(64), default="")
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, nullable=False)
