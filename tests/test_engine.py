"""排产引擎单元测试：产能互斥、技能准入、工序先后、冻结保持。"""

from datetime import datetime

import pytest

from app.engine.calendar import ShopCalendar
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


@pytest.mark.parametrize("solver", [solve_heuristic, solve_cpsat])
def test_engines_keep_fixed_chain_and_block_missing_resources(solver):
    fixed = [FixedAssignment(key="A-1", machine_id=1, operator_id=1, start=0, duration=120)]
    problem = build_problem(fixed=fixed)
    result = solver(problem)
    assert result["assignments"]["A-1"] == {
        "machine_id": 1, "operator_id": 1, "start": 0, "end": 120, "frozen": True,
    }
    assert result["assignments"]["A-2"]["start"] >= 120
    assert not result["unscheduled"]

    no_resource = build_problem()
    no_resource.tasks[0].eligible_machines = []
    result = solver(no_resource)
    assert "A-1" not in result["assignments"] and "A-2" not in result["assignments"]
    assert {row["task"] for row in result["unscheduled"]} >= {"A-1", "A-2"}
    assert "B-1" in result["assignments"]  # 一张坏订单不能阻断其他订单


@pytest.mark.parametrize("solver", [solve_heuristic, solve_cpsat])
def test_engines_do_not_schedule_beyond_horizon(solver):
    problem = build_problem()
    problem.horizon = 100
    result = solver(problem)
    assert set(result["assignments"]) == {"B-1"}
    assert all(a["end"] <= problem.horizon for a in result["assignments"].values())
    assert {row["task"] for row in result["unscheduled"]} == {"A-1", "A-2"}
    assert all(row["reason"] for row in result["unscheduled"])


def test_unattended_gaps_cover_each_calendar_day_including_sunday():
    calendar = ShopCalendar(start=datetime(2026, 12, 18), days=4)
    blocks = calendar.unattended_gap_blocks()
    starts = [calendar.to_datetime(start) for start, _ in blocks]
    assert [start.date().isoformat() for start in starts] == [
        "2026-12-18", "2026-12-19", "2026-12-21",
    ]
    assert all(start.hour == 4 for start in starts)
    assert all(calendar.to_datetime(end).hour == 8 for _, end in blocks)


def test_unattended_gaps_follow_work_segments_not_natural_offsets():
    saturday = ShopCalendar(start=datetime(2026, 12, 19, 12, 0), days=3)
    blocks = saturday.unattended_gap_blocks()
    assert [(saturday.to_datetime(s).isoformat(), saturday.to_datetime(e).isoformat()) for s, e in blocks] == [
        ("2026-12-21T04:00:00", "2026-12-21T08:00:00"),
    ]

    shifts = ShopCalendar(start=datetime(2026, 12, 18, 12, 0), days=4,
                          workday_windows=[(8 * 60, 18 * 60)])
    assert shifts.unattended_gap_blocks() == []
    early_shifts = ShopCalendar(start=datetime(2026, 12, 18, 12, 0), days=4,
                                workday_windows=[(0, 12 * 60)])
    assert [(early_shifts.to_datetime(s).isoformat(), early_shifts.to_datetime(e).isoformat())
            for s, e in early_shifts.unattended_gap_blocks()] == [
        ("2026-12-19T04:00:00", "2026-12-19T08:00:00"),
        ("2026-12-21T04:00:00", "2026-12-21T08:00:00"),
    ]

    inside_gap = ShopCalendar(start=datetime(2026, 12, 18, 5, 0), days=1)
    assert inside_gap.unattended_gap_blocks() == [(0, 180)]


@pytest.mark.parametrize("solver", [solve_heuristic, solve_cpsat])
def test_fixed_successor_never_allows_unfixed_predecessor_to_overtake(solver):
    fixed = [FixedAssignment(key="A-2", machine_id=1, operator_id=1, start=60, duration=60)]
    problem = build_problem(fixed=fixed)
    result = solver(problem)
    assert result["assignments"]["A-2"]["frozen"] is True
    assert "A-1" not in result["assignments"]
    assert {row["task"] for row in result["unscheduled"]} == {"A-1"}
