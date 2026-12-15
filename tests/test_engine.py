"""排产引擎单元测试：产能互斥、技能准入、工序先后、冻结保持。"""

from app.engine.cpsat_solver import solve_cpsat
from app.engine.heuristic import solve_heuristic
from app.engine.model import FixedAssignment, Operator, Problem, Task, WorkCenter


def build_problem(fixed: list[FixedAssignment] | None = None) -> Problem:
    machines = {
        1: WorkCenter(id=1, code="M1", name="五轴", machine_type="mill", precision_grade=3),
        2: WorkCenter(id=2, code="M2", name="三轴", machine_type="mill", precision_grade=2),
    }
    operators = {
        1: Operator(id=1, code="W1", name="王强", level=4, skills={"mill": 4}),
        2: Operator(id=2, code="W2", name="李敏", level=2, skills={"mill": 2}),
    }
    tasks = [
        Task(key="A-1", order_id=1, order_code="A", product_code="P1", product_family="A", seq=1,
             name="粗铣", process_type="mill", duration=120, quantity=10, required_level=3,
             min_start=0, due=600, priority=3, weight=40,
             eligible_machines=[1, 2], eligible_operators=[1]),
        Task(key="A-2", order_id=1, order_code="A", product_code="P1", product_family="A", seq=2,
             name="精铣", process_type="mill", duration=90, quantity=10, required_level=3,
             min_start=0, due=600, priority=3, weight=40,
             eligible_machines=[1], eligible_operators=[1]),
        Task(key="B-1", order_id=2, order_code="B", product_code="P2", product_family="B", seq=1,
             name="粗铣", process_type="mill", duration=80, quantity=8, required_level=1,
             min_start=0, due=1200, priority=1, weight=5,
             eligible_machines=[1, 2], eligible_operators=[1, 2]),
    ]
    return Problem(tasks=tasks, machines=machines, operators=operators, horizon=4000, fixed=fixed or [])


def check_assignment(problem: Problem, assignments: dict) -> None:
    for key, a in assignments.items():
        assert a["end"] - a["start"] > 0
    for resource in ("machine_id", "operator_id"):
        by_resource: dict[int, list] = {}
        for a in assignments.values():
            by_resource.setdefault(a[resource], []).append(a)
        for items in by_resource.values():
            items.sort(key=lambda x: x["start"])
            for prev, cur in zip(items, items[1:]):
                assert cur["start"] >= prev["end"], f"{resource} 重叠"
    assert assignments["A-2"]["start"] >= assignments["A-1"]["end"]
    assert assignments["A-1"]["operator_id"] == 1
    assert assignments["A-2"]["machine_id"] == 1


def test_heuristic_respects_constraints():
    problem = build_problem()
    result = solve_heuristic(problem)
    check_assignment(problem, result["assignments"])


def test_cpsat_respects_constraints():
    problem = build_problem()
    result = solve_cpsat(problem, time_limit=3)
    assert result is not None
    assert result["assignments"], result["status"]
    check_assignment(problem, result["assignments"])


def test_frozen_task_kept_and_blocks_machine():
    fixed = [FixedAssignment(key="A-1", machine_id=1, operator_id=1, start=0, duration=120)]
    problem = build_problem(fixed=fixed)
    result = solve_heuristic(problem)
    assert result["assignments"]["A-1"]["start"] == 0
    assert result["assignments"]["A-2"]["start"] >= 120
    assert result["assignments"]["A-2"]["machine_id"] == 1


def test_one_person_multiple_machines_allows_overlap():
    """一人多机看管比：看管比 2 时，同一人员可同时看管两台设备。"""
    machines = {
        1: WorkCenter(id=1, code="M1", name="三轴一", machine_type="mill3", capabilities={"mill3": 1}),
        2: WorkCenter(id=2, code="M2", name="三轴二", machine_type="mill3", capabilities={"mill3": 1}),
    }
    operators = {1: Operator(id=1, code="W1", name="李宇", level=3, skills={"mill3": 3}, machines_per_person=2)}
    tasks = [
        Task(key="A-1", order_id=1, order_code="A", product_code="P", product_family="A", seq=1,
             name="三轴铣", process_type="mill3", duration=120, quantity=10, required_level=2,
             min_start=0, due=600, priority=2, weight=15, eligible_machines=[1, 2], eligible_operators=[1]),
        Task(key="B-1", order_id=2, order_code="B", product_code="P", product_family="A", seq=1,
             name="三轴铣", process_type="mill3", duration=120, quantity=10, required_level=2,
             min_start=0, due=600, priority=2, weight=15, eligible_machines=[1, 2], eligible_operators=[1]),
    ]
    problem = Problem(tasks=tasks, machines=machines, operators=operators, horizon=4000)
    result = solve_heuristic(problem)
    a, b = result["assignments"]["A-1"], result["assignments"]["B-1"]
    assert a["operator_id"] == 1 and b["operator_id"] == 1
    # 两台设备并行，人员看管比 2 允许重叠
    assert a["machine_id"] != b["machine_id"]
    assert a["start"] == 0 and b["start"] == 0


def test_machine_priority_prefers_first_choice():
    """设备优先等级：首选设备占满后，补位设备承担溢出（不产生未排工序）。"""
    machines = {
        1: WorkCenter(id=1, code="M1", name="四轴", machine_type="mill4", capabilities={"mill4": 1}),
        2: WorkCenter(id=2, code="M2", name="五轴", machine_type="mill5", capabilities={"mill4": 2}),
    }
    operators = {1: Operator(id=1, code="W1", name="钱旭", level=3, skills={"mill4": 3}, machines_per_person=2)}
    tasks = [
        Task(key=f"O{i}-1", order_id=i, order_code=f"O{i}", product_code="P", product_family="A",
             seq=1, name="四轴铣", process_type="mill4", duration=120, quantity=10, required_level=2,
             min_start=0, due=4000, priority=2, weight=15,
             eligible_machines=[1, 2], eligible_operators=[1],
             machine_penalty={1: 0, 2: 1})
        for i in range(3)
    ]
    problem = Problem(tasks=tasks, machines=machines, operators=operators, horizon=4000)
    result = solve_heuristic(problem)
    assert len(result["assignments"]) == 3
    first_choice = sum(1 for a in result["assignments"].values() if a["machine_id"] == 1)
    fallback = sum(1 for a in result["assignments"].values() if a["machine_id"] == 2)
    assert first_choice >= 1 and fallback >= 1  # 首选优先，溢出补位，且无未排工序
