"""数据模型 v2：主数据（产品/工艺/设备/人员）、订单与生产编号、排产版本、报工与异常事件。

对齐「一木乐业」真实车间（34 台设备 / 32 名人员 / 多品种小批量）：

- 设备带轴型（三轴/四轴/五轴/龙门/长桁/重切/车铣复合/排刀车/钳工配套）与隶属车间，
  capabilities 是「工序类型 -> 优先等级」能力矩阵（1 首选 / 2 补位 / 3 仅紧急，缺省不可用）；
- 人员带「一人多机看管比」machines_per_person（硬约束：同一人同时看管台数上限）；
- 订单按「生产编号」建卡：code 即生产编号（追溯链：出厂编号 ↔ 生产编号 ↔ 客户订单编号），
  并双口径记录「客户要求交期 due_date」与「内部承诺 planned_due_date」；
- 在制状态收敛为受控枚举 WIP_STATUSES（12 种，替代现场 48 种自由文本）。
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base

# 在制状态受控字典（把现场 48 种取值压缩为 12 种）
WIP_STATUSES = [
    "待料", "待资料", "待加工", "加工中", "待检", "热处理",
    "外协", "钳工", "待入库", "已入库", "已交付", "暂停",
]

# 工序类型受控枚举（排产引擎能力匹配的键）
PROCESS_TYPES = [
    "mill3", "mill4", "mill5", "gantry", "stringer", "heavy",
    "millturn", "turn", "hone", "grind", "bench", "inspect",
    "saw", "edm", "heat", "surface",
]

PROCESS_LABELS = {
    "mill3": "三轴铣", "mill4": "四轴铣", "mill5": "五轴铣",
    "gantry": "龙门", "stringer": "长桁", "heavy": "重切",
    "millturn": "车铣复合", "turn": "数控车", "hone": "珩磨",
    "grind": "磨床", "bench": "钳工", "inspect": "终检",
    "saw": "下料", "edm": "电火花/线切割", "heat": "热处理", "surface": "表面处理",
}


class Product(Base):
    """零件（图号级）：工艺路线挂在零件上。"""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(64))
    material: Mapped[str] = mapped_column(String(32), default="")
    tolerance_um: Mapped[int] = mapped_column(Integer, default=20)
    family: Mapped[str] = mapped_column(String(16), default="A")
    drawing_no: Mapped[str] = mapped_column(String(32), default="")
    note: Mapped[str] = mapped_column(Text, default="")

    routings: Mapped[list["Routing"]] = relationship(back_populates="product", cascade="all, delete-orphan")


class Routing(Base):
    """工艺路线：一道标准工序（含换型准备 2H、首件 1H、外协标记）。"""

    __tablename__ = "routings"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    seq: Mapped[int] = mapped_column(Integer)
    name: Mapped[str] = mapped_column(String(64))
    process_type: Mapped[str] = mapped_column(String(16))
    std_minutes: Mapped[float] = mapped_column(Float, default=1.0)   # 单件工时
    setup_minutes: Mapped[int] = mapped_column(Integer, default=120)  # 换型准备（默认 2H）
    first_article_minutes: Mapped[int] = mapped_column(Integer, default=60)  # 首件检验（默认 1H）
    required_level: Mapped[int] = mapped_column(Integer, default=2)   # 所需技能等级（1初级/2中级/3高级）
    machine_type: Mapped[str] = mapped_column(String(16))
    min_precision: Mapped[int] = mapped_column(Integer, default=1)
    is_outsourced: Mapped[bool] = mapped_column(Boolean, default=False)
    outsource_vendor: Mapped[str] = mapped_column(String(64), default="")

    product: Mapped[Product] = relationship(back_populates="routings")


class Machine(Base):
    __tablename__ = "machines"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True)
    name: Mapped[str] = mapped_column(String(64))
    machine_type: Mapped[str] = mapped_column(String(16))
    axis_type: Mapped[str] = mapped_column(String(16), default="")     # 三轴/四轴/五轴/龙门/长桁/重切/车铣复合/排刀车/…
    workshop: Mapped[str] = mapped_column(String(16), default="")
    brand: Mapped[str] = mapped_column(String(32), default="")
    model: Mapped[str] = mapped_column(String(32), default="")
    travel: Mapped[str] = mapped_column(String(64), default="")        # 行程范围
    spindle_rpm: Mapped[str] = mapped_column(String(32), default="")   # 主轴转速
    accuracy: Mapped[str] = mapped_column(String(64), default="")      # 精度
    precision_grade: Mapped[int] = mapped_column(Integer, default=1)   # 1 普通 / 2 精密 / 3 超精密
    capabilities: Mapped[dict] = mapped_column(JSON, default=dict)     # 工序类型 -> 优先等级
    efficiency: Mapped[float] = mapped_column(Float, default=1.0)
    efficiency_factor: Mapped[float] = mapped_column(Float, default=1.0)  # 预留，暂不启用
    status: Mapped[str] = mapped_column(String(16), default="running")  # running / down / maintenance
    shift_pattern: Mapped[str] = mapped_column(String(16), default="两班")
    note: Mapped[str] = mapped_column(Text, default="")


class Worker(Base):
    __tablename__ = "workers"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(16), unique=True)
    name: Mapped[str] = mapped_column(String(32), index=True)
    level: Mapped[int] = mapped_column(Integer, default=3)             # 1初级/2中级/3高级
    skills: Mapped[dict] = mapped_column(JSON, default=dict)           # 工序类型 -> 技能等级
    workshop: Mapped[str] = mapped_column(String(16), default="")
    shift_group: Mapped[str] = mapped_column(String(16), default="两班")  # 白班/夜班/两班
    machines_per_person: Mapped[int] = mapped_column(Integer, default=2)  # 一人多机看管比
    shift: Mapped[str] = mapped_column(String(16), default="白班")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    note: Mapped[str] = mapped_column(Text, default="")


class Order(Base):
    """生产订单（生产编号级）：code 即唯一生产编号，customer_order_no 归组到客户订单。"""

    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True)  # 生产编号
    customer_order_no: Mapped[str] = mapped_column(String(32), default="")   # 客户订单编号
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    part_no: Mapped[str] = mapped_column(String(32), default="")
    drawing_no: Mapped[str] = mapped_column(String(32), default="")
    qty: Mapped[int] = mapped_column(Integer)
    due_date: Mapped[datetime] = mapped_column(DateTime, index=True)          # 客户要求交期
    planned_due_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)  # 内部承诺交期
    material_ready_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)  # 齐套/程序就绪
    priority: Mapped[int] = mapped_column(Integer, default=2)  # 1 普通 / 2 较高 / 3 紧急
    release_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    status: Mapped[str] = mapped_column(String(16), default="open")  # open / scheduled / done / cancelled
    wip_status: Mapped[str] = mapped_column(String(16), default="待加工")  # 受控在制状态
    customer: Mapped[str] = mapped_column(String(64), default="")
    note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    product: Mapped[Product] = relationship()


class ScheduleVersion(Base):
    __tablename__ = "schedule_versions"
    __table_args__ = (
        Index("uq_schedule_single_published", text("(1)"), unique=True,
              sqlite_where=text("status = 'published'"),
              postgresql_where=text("status = 'published'")),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    strategy: Mapped[str] = mapped_column(String(16), default="balanced")
    solver: Mapped[str] = mapped_column(String(16), default="cp-sat")
    status: Mapped[str] = mapped_column(String(16), default="ok")
    time_limit: Mapped[float] = mapped_column(Float, default=20.0)
    solve_seconds: Mapped[float] = mapped_column(Float, default=0.0)
    horizon_start: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    objective: Mapped[dict] = mapped_column(JSON, default=dict)
    note: Mapped[str] = mapped_column(Text, default="")
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("schedule_versions.id"), nullable=True)

    assignments: Mapped[list["Assignment"]] = relationship(back_populates="version", cascade="all, delete-orphan")


class Assignment(Base):
    """排产任务（job = 生产编号 × 工序），含实际报工字段。"""

    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(primary_key=True)
    version_id: Mapped[int] = mapped_column(ForeignKey("schedule_versions.id"), index=True)
    order_id: Mapped[int | None] = mapped_column(ForeignKey("orders.id"), nullable=True)
    production_no: Mapped[str] = mapped_column(String(32), default="")  # 生产编号
    task_key: Mapped[str] = mapped_column(String(48), index=True)
    seq: Mapped[int] = mapped_column(Integer, default=1)
    op_name: Mapped[str] = mapped_column(String(64), default="")
    process_type: Mapped[str] = mapped_column(String(16), default="")
    order_code: Mapped[str] = mapped_column(String(32), default="")
    product_code: Mapped[str] = mapped_column(String(32), default="")
    machine_code: Mapped[str] = mapped_column(String(16), default="")
    operator_code: Mapped[str] = mapped_column(String(32), default="")
    machine_id: Mapped[int] = mapped_column(Integer, default=0)
    operator_id: Mapped[int] = mapped_column(Integer, default=0)
    start: Mapped[datetime] = mapped_column(DateTime)
    end: Mapped[datetime] = mapped_column(DateTime)
    quantity: Mapped[int] = mapped_column(Integer, default=0)
    priority: Mapped[int] = mapped_column(Integer, default=2)
    status: Mapped[str] = mapped_column(String(16), default="planned")  # planned / doing / done
    frozen: Mapped[bool] = mapped_column(Boolean, default=False)
    first_article_minutes: Mapped[int] = mapped_column(Integer, default=0)
    good_qty: Mapped[int] = mapped_column(Integer, default=0)
    scrap_qty: Mapped[int] = mapped_column(Integer, default=0)
    actual_start: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    actual_end: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    actual_minutes: Mapped[int] = mapped_column(Integer, default=0)  # 实际加工工时（报工采集）
    reported_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    note: Mapped[str] = mapped_column(Text, default="")

    version: Mapped[ScheduleVersion] = relationship(back_populates="assignments")


class ProgressReport(Base):
    __tablename__ = "progress_reports"
    __table_args__ = (
        UniqueConstraint("assignment_id", "idempotency_key", name="uq_progress_assignment_idempotency"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    assignment_id: Mapped[int] = mapped_column(ForeignKey("assignments.id"), index=True)
    idempotency_key: Mapped[str | None] = mapped_column(String(80), nullable=True)
    production_no: Mapped[str] = mapped_column(String(32), default="")
    good_qty: Mapped[int] = mapped_column(Integer, default=0)
    scrap_qty: Mapped[int] = mapped_column(Integer, default=0)
    actual_minutes: Mapped[int] = mapped_column(Integer, default=0)
    operator_name: Mapped[str] = mapped_column(String(32), default="")
    note: Mapped[str] = mapped_column(Text, default="")
    request_hash: Mapped[str] = mapped_column(String(64), default="")
    reported_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class EventLog(Base):
    """现场异常：设备故障/保养、人员请假、插单、批量变更、外协回厂等。"""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(24), index=True)  # breakdown/leave/maintenance/insert/quantity/outsource
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    message: Mapped[str] = mapped_column(Text, default="")
    start: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    end: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class ProductionDocument(Base):
    """受控文档/结构变更：原内容、拟议内容、审批与回退都留版本，不直接覆写。"""

    __tablename__ = "production_documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    path: Mapped[str] = mapped_column(String(255), index=True)
    revision: Mapped[int] = mapped_column(Integer, default=1)
    title: Mapped[str] = mapped_column(String(200), default="")
    content: Mapped[str] = mapped_column(Text, default="")
    proposed_content: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(24), default="approved")  # approved / proposed / superseded
    change_note: Mapped[str] = mapped_column(Text, default="")
    created_by: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    reviewed_by: Mapped[str] = mapped_column(String(64), default="")
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class DocumentLink(Base):
    """文档与业务对象的关联，供 AI 按订单/产品/工艺定位受控资料。"""

    __tablename__ = "document_links"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("production_documents.id"), index=True)
    entity_type: Mapped[str] = mapped_column(String(24), index=True)  # order / product / routing / machine
    entity_code: Mapped[str] = mapped_column(String(64), index=True)
