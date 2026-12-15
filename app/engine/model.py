"""排产问题的领域模型（与 Web 层、数据库解耦，便于单元测试与替换求解器）。

v2 变更（对齐真实车间）：
- WorkCenter 增加轴型/车间/设备能力矩阵（capabilities: 工序类型 -> 优先等级 1首选/2补位/3紧急）与效率系数；
- Operator 增加「一人多机看管比」machines_per_person（硬约束：同一人同时看管台数上限）；
- Task 增加设备补位罚项、首件、内部承诺交期与上一版扰动信息（最小扰动重排）。
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class WorkCenter:
    """设备（工作中心）。

    capabilities 是「工序类型 -> 优先等级」矩阵：1=首选，2=补位，3=仅紧急可用，缺省=不可用。
    例如四轴加工中心：{"mill4": 1, "mill3": 2}（四轴首选，三轴可补位）。
    """

    id: int
    code: str
    name: str
    machine_type: str                      # 主设备类别键（如 "mill3" / "turn" / "grind"）
    precision_grade: int = 1
    axis_type: str = ""                    # 轴型/类别（三轴/四轴/五轴/龙门/长桁/重切/车铣复合/排刀车/…）
    workshop: str = ""                     # 隶属车间
    capabilities: dict[str, int] = field(default_factory=dict)
    blocks: list[tuple[int, int]] = field(default_factory=list)  # 不可用区间（分钟）
    efficiency: float = 1.0
    efficiency_factor: float = 1.0         # 预留字段（企业暂不启用，默认 1.0）


@dataclass
class Operator:
    """操作人员。machines_per_person 为一人多机看管比上限。"""

    id: int
    code: str
    name: str
    level: int
    skills: dict[str, int] = field(default_factory=dict)  # 工序类型 -> 技能等级
    machines_per_person: int = 1
    workshop: str = ""
    shift_group: str = "两班"
    blocks: list[tuple[int, int]] = field(default_factory=list)


@dataclass
class Task:
    """一道工序任务（生产编号 × 工艺路线工序）。"""

    key: str
    order_id: int
    order_code: str
    product_code: str
    product_family: str
    seq: int
    name: str
    process_type: str
    duration: int                       # 分钟（含批量加工 + 换型准备 + 首件检验）
    quantity: int
    required_level: int
    min_start: int = 0                  # 可开工时间（物料/程序齐套）
    due: int = 0                        # 客户要求交期（分钟坐标，主目标）
    planned_due: int = 0                # 内部承诺交期（双口径，展示/预警用）
    priority: int = 2
    weight: int = 10
    eligible_machines: list[int] = field(default_factory=list)
    eligible_operators: list[int] = field(default_factory=list)
    machine_penalty: dict[int, int] = field(default_factory=dict)  # 设备补位罚项（首选0/补位1/紧急2）
    setup_minutes: int = 0
    first_article_minutes: int = 0
    outsourced: bool = False
    prev_start: int | None = None       # 上一版计划开工（用于最小扰动重排）
    disturbance_weight: int = 0         # >0 表示存在上一版计划，需计入扰动罚项

    @property
    def pairs(self) -> list[tuple[int, int]]:
        return [(m, w) for m in self.eligible_machines for w in self.eligible_operators]


@dataclass
class FixedAssignment:
    """冻结的工序（已开工 / 已完工 / 冻结窗口内），重排时必须原样保留。"""

    key: str
    machine_id: int
    operator_id: int
    start: int
    duration: int

    @property
    def end(self) -> int:
        return self.start + self.duration


@dataclass
class Problem:
    tasks: list[Task]
    machines: dict[int, WorkCenter]
    operators: dict[int, Operator]
    horizon: int
    fixed: list[FixedAssignment] = field(default_factory=list)
    windows: list[tuple[int, int]] = field(default_factory=list)  # 可开工时段（每班次连续区间）
    warnings: list[str] = field(default_factory=list)
    now: int = 0
    # 最小扰动：半冻结区内仅允许平移、不允许换机的 task_key 集合（机器已锁定）
    semi_frozen: set[str] = field(default_factory=set)

    def machine(self, mid: int) -> WorkCenter:
        return self.machines[mid]

    def operator(self, oid: int) -> Operator:
        return self.operators[oid]
