"""CP-SAT 有限产能排产模型（OR-Tools）。

决策变量：每道工序的开工时间，以及「设备-人员」配对选择（可选区间）。
约束：
  1. 每道工序必须且只能选择一组满足设备能力/人员技能的组合；
  2. 同一设备同一时刻只能执行一道工序（NoOverlap）；
  3. 同一人员同一时刻看管台数 <= 看管比 machines_per_person（AddCumulative，一人多机）；
  4. 同一订单的工序严格按工艺路线先后执行；
  5. 设备故障、保养、人员请假/无人窗口等以不可用区间参与资源约束；
  6. 已开工/冻结工序以固定区间占用资源，不参与重排。
目标：加权拖期 + 完工跨度 + 流程时间 + 设备补位罚项 + 最小扰动罚项，权重由策略给出。
"""

from __future__ import annotations

import time
from collections import defaultdict

try:  # OR-Tools 为可选依赖，缺失时自动降级到启发式
    from ortools.sat.python import cp_model
except Exception:  # pragma: no cover
    cp_model = None

from .model import Problem

DEFAULT_WEIGHTS = {"tardiness": 100, "flow": 1, "makespan": 2, "penalty": 8}


def cpsat_available() -> bool:
    return cp_model is not None


def solve_cpsat(problem: Problem, weights: dict | None = None, time_limit: float = 20.0,
                warm_start: bool = True) -> dict | None:
    if cp_model is None:
        return None
    weights = {**DEFAULT_WEIGHTS, **(weights or {})}
    started = time.perf_counter()
    horizon = int(max(problem.horizon, 1))
    model = cp_model.CpModel()

    machine_intervals: dict[int, list] = defaultdict(list)
    operator_intervals: dict[int, list] = defaultdict(list)

    # 冻结工序作为固定区间占用资源
    for fixed in problem.fixed:
        iv = model.NewFixedSizeIntervalVar(int(fixed.start), int(fixed.duration), f"fx_{fixed.key}")
        machine_intervals[fixed.machine_id].append(iv)
        operator_intervals[fixed.operator_id].append(iv)

    starts, ends = {}, {}
    choice_vars: dict[tuple[str, int, int]] = {}
    fixed_keys = {f.key for f in problem.fixed}
    for task in problem.tasks:
        if not task.pairs or task.key in fixed_keys:
            continue
        duration = max(1, int(task.duration))
        start = model.NewIntVar(int(task.min_start), max(int(task.min_start), horizon - duration), f"s_{task.key}")
        end = model.NewIntVar(duration, horizon, f"e_{task.key}")
        model.Add(end == start + duration)
        starts[task.key], ends[task.key] = start, end
        if problem.windows:
            ranges = []
            for win_start, win_end in problem.windows:
                if win_end - win_start < duration:
                    continue
                lo = max(win_start, task.min_start)
                hi = win_end - duration
                if hi >= lo:
                    ranges.append([int(lo), int(hi)])
            if ranges:
                model.AddLinearExpressionInDomain(start, cp_model.Domain.FromIntervals(ranges))
        choices = []
        for mid, wid in task.pairs:
            present = model.NewBoolVar(f"p_{task.key}_{mid}_{wid}")
            interval = model.NewOptionalIntervalVar(start, duration, end, present, f"i_{task.key}_{mid}_{wid}")
            machine_intervals[mid].append(interval)
            operator_intervals[wid].append(interval)
            choices.append(present)
            choice_vars[(task.key, mid, wid)] = present
        model.AddExactlyOne(choices)

    # 工序先后顺序
    by_order: dict[int, list] = defaultdict(list)
    for task in problem.tasks:
        if task.key in starts:
            by_order[task.order_id].append(task)
    for items in by_order.values():
        items.sort(key=lambda t: t.seq)
        for prev, cur in zip(items, items[1:]):
            model.Add(starts[cur.key] >= ends[prev.key])

    # 设备不可用区间（故障/保养）
    for mid, center in problem.machines.items():
        for idx, (begin, end) in enumerate(center.blocks):
            if end > begin:
                machine_intervals[mid].append(
                    model.NewFixedSizeIntervalVar(int(begin), int(end - begin), f"blk_m{mid}_{idx}")
                )
    # 人员不可用区间（请假/无人窗口）
    for oid, operator in problem.operators.items():
        for idx, (begin, end) in enumerate(operator.blocks):
            if end > begin:
                operator_intervals[oid].append(
                    model.NewFixedSizeIntervalVar(int(begin), int(end - begin), f"blk_o{oid}_{idx}")
                )

    # 设备：NoOverlap（每台同时只干一件）
    for mid, intervals in machine_intervals.items():
        if intervals:
            model.AddNoOverlap(intervals)
    # 人员：一人多机看管比（同一人同时看管台数 <= machines_per_person）
    for oid, intervals in operator_intervals.items():
        if intervals:
            cap = max(1, int(problem.operators[oid].machines_per_person))
            if cap <= 1:
                model.AddNoOverlap(intervals)
            else:
                model.AddCumulative(intervals, [1] * len(intervals), cap)

    # 拖期（按客户要求交期）
    tardiness_vars = []
    for oid, items in by_order.items():
        last = items[-1]
        due = last.due or horizon
        late = model.NewIntVar(0, horizon, f"late_{oid}")
        model.Add(late >= ends[last.key] - int(due))
        tardiness_vars.append((late, last.weight))

    if warm_start and problem.tasks:
        # 用启发式解作为初始提示，加速获得可行解
        try:
            from .heuristic import solve_heuristic

            hint = solve_heuristic(problem)
            for key, item in hint["assignments"].items():
                if key in starts and not item.get("frozen"):
                    model.AddHint(starts[key], int(item["start"]))
        except Exception:
            pass

    makespan = model.NewIntVar(0, horizon, "makespan")
    if ends:
        model.AddMaxEquality(makespan, list(ends.values()))
    else:
        model.Add(makespan == 0)

    objective_terms = [weights["tardiness"] * w * late for late, w in tardiness_vars]
    objective_terms.append(weights["makespan"] * makespan)
    objective_terms.extend(weights["flow"] * s for s in starts.values())
    # 设备补位罚项：优先等级越高（补位/紧急）代价越大
    task_by_key = {t.key: t for t in problem.tasks}
    for (key, mid, _wid), present in choice_vars.items():
        penalty = task_by_key[key].machine_penalty.get(mid, 0)
        if penalty:
            objective_terms.append(weights["penalty"] * penalty * present)
    # 最小扰动罚项：偏离上一版计划的工序计移动成本
    for task in problem.tasks:
        if task.key in starts and task.disturbance_weight > 0 and task.prev_start is not None:
            moved = model.NewBoolVar(f"mv_{task.key}")
            prev = int(task.prev_start)
            model.Add(starts[task.key] - prev <= horizon * moved)
            model.Add(prev - starts[task.key] <= horizon * moved)
            objective_terms.append(task.disturbance_weight * moved)

    model.Minimize(sum(objective_terms))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(time_limit)
    solver.parameters.num_search_workers = 8
    solver.parameters.random_seed = 42
    status = solver.Solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return {
            "assignments": {},
            "unscheduled": [{"task": t.key, "reason": "约束求解无可行解"} for t in problem.tasks],
            "status": solver.StatusName(status),
            "solver": "cp-sat",
            "solve_seconds": round(time.perf_counter() - started, 3),
            "objective": {},
        }

    assignments: dict[str, dict] = {}
    for task in problem.tasks:
        if task.key not in starts:
            continue
        for mid, wid in task.pairs:
            present = solver.BooleanValue(choice_vars[(task.key, mid, wid)])
            if present:
                assignments[task.key] = {
                    "machine_id": mid,
                    "operator_id": wid,
                    "start": int(solver.Value(starts[task.key])),
                    "end": int(solver.Value(ends[task.key])),
                    "frozen": False,
                }
                break

    return {
        "assignments": assignments,
        "unscheduled": [],
        "status": solver.StatusName(status),
        "solver": "cp-sat",
        "solve_seconds": round(time.perf_counter() - started, 3),
        "objective": {"value": round(solver.ObjectiveValue(), 2), "bound": round(solver.BestObjectiveBound(), 2)},
    }
