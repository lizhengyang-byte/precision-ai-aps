"""快速启发式排产（列表调度）：作为 CP-SAT 的兜底，也用于「排产预演」。

规则：按交期/优先级依次取订单，沿工艺路线逐道工序，选择最早可完工的
「设备 + 人员」组合；设备 1:1 互斥，人员按「一人多机看管比」限制同时看管台数，
并优先选择首选设备（补位设备计入成本）。支持按产品族成组投产以减少换型。
"""

from __future__ import annotations

import time
from collections import defaultdict

from .model import Problem


def _free_slot(blocks: list[tuple[int, int]], earliest: int, duration: int) -> int:
    """在一串互斥区间中找到 >= earliest 且长度足够的空闲起点。"""
    t = max(0, earliest)
    for begin, end in sorted(blocks):
        if end <= t:
            continue
        if t + duration <= begin:
            return t
        if begin <= t < end:
            t = end
    return t


def _operator_start(unavailable: list[tuple[int, int]], busy: list[tuple[int, int]],
                    earliest: int, duration: int, capacity: int) -> int:
    """在满足不可用区间（1:1 禁止）+ 看管比上限的前提下，找人员最早可开工时刻。"""
    capacity = max(1, capacity)
    t = max(0, earliest)
    for _ in range(400):
        moved = False
        for begin, end in sorted(unavailable):
            if begin < t + duration and t < end:
                t = end
                moved = True
                break
        if moved:
            continue
        overlapping_ends = [e for s, e in busy if s < t + duration and t < e]
        if len(overlapping_ends) < capacity:
            return t
        t = min(overlapping_ends)
    return t


def _align_window(windows: list[tuple[int, int]], start: int, duration: int) -> int | None:
    """把开工时间推到能完整容纳该工序的班次内；找不到时明确返回不可排。"""
    if not windows:
        return start
    for win_start, win_end in windows:
        if win_end - win_start < duration:
            continue
        if start < win_start:
            return win_start
        if start <= win_end - duration:
            return start
    return None


def solve_heuristic(problem: Problem, group_families: bool = False) -> dict:
    started = time.perf_counter()
    machine_blocks: dict[int, list[tuple[int, int]]] = defaultdict(list)
    operator_unavailable: dict[int, list[tuple[int, int]]] = defaultdict(list)
    operator_busy: dict[int, list[tuple[int, int]]] = defaultdict(list)
    capacity: dict[int, int] = {}
    for m in problem.machines.values():
        machine_blocks[m.id].extend(m.blocks)
    for o in problem.operators.values():
        operator_unavailable[o.id].extend(o.blocks)
        capacity[o.id] = max(1, o.machines_per_person)

    assignments: dict[str, dict] = {}
    unscheduled: list[dict] = []

    # 冻结工序先占坑
    for fixed in problem.fixed:
        machine_blocks[fixed.machine_id].append((fixed.start, fixed.end))
        operator_busy[fixed.operator_id].append((fixed.start, fixed.end))
        assignments[fixed.key] = {
            "machine_id": fixed.machine_id,
            "operator_id": fixed.operator_id,
            "start": fixed.start,
            "end": fixed.end,
            "frozen": True,
        }

    tasks_by_order: dict[int, list] = defaultdict(list)
    for t in problem.tasks:
        tasks_by_order[t.order_id].append(t)
    for items in tasks_by_order.values():
        items.sort(key=lambda x: x.seq)

    order_ids = list(tasks_by_order)
    if group_families:
        order_ids.sort(key=lambda oid: (tasks_by_order[oid][0].product_family, tasks_by_order[oid][0].due))
    else:
        order_ids.sort(key=lambda oid: (tasks_by_order[oid][0].due, -tasks_by_order[oid][0].priority))

    fixed_keys = {f.key for f in problem.fixed}
    fixed_end_by_key = {f.key: f.end for f in problem.fixed}

    for oid in order_ids:
        items = tasks_by_order[oid]
        first_fixed = next((i for i, task in enumerate(items) if task.key in fixed_keys), None)
        if first_fixed is not None and any(t.key not in fixed_keys for t in items[:first_fixed]):
            reason = "冻结后道之前仍有未执行前道，需先解除冻结或处理工艺路线"
            unscheduled.extend({"task": t.key, "reason": reason} for t in items if t.key not in fixed_keys)
            continue
        chain_end = max(
            (fixed_end_by_key.get(t.key, 0) for t in tasks_by_order[oid] if t.key in fixed_keys),
            default=0,
        )
        for task in tasks_by_order[oid]:
            if task.key in fixed_keys:
                chain_end = max(chain_end, fixed_end_by_key[task.key])
                continue
            if not task.pairs:
                reason = "没有同时满足设备能力与人员技能的可用组合"
                unscheduled.append({"task": task.key, "reason": reason})
                for successor in tasks_by_order[oid]:
                    if successor.seq > task.seq and successor.key not in fixed_keys:
                        unscheduled.append({"task": successor.key, "reason": f"前道 {task.key} 未排入，不能跳序"})
                break
            if task.min_start < 0 or task.min_start + task.duration > problem.horizon:
                unscheduled.append({"task": task.key, "reason": "超出排产视野"})
                for successor in tasks_by_order[oid]:
                    if successor.seq > task.seq and successor.key not in fixed_keys:
                        unscheduled.append({"task": successor.key, "reason": f"前道 {task.key} 未排入，不能跳序"})
                break
            earliest = max(task.min_start, chain_end)
            best = None
            for mid, wid in task.pairs:
                penalty = task.machine_penalty.get(mid, 0)
                cand = earliest
                for _ in range(8):
                    m_start = _free_slot(machine_blocks[mid], cand, task.duration)
                    o_start = _operator_start(operator_unavailable[wid], operator_busy[wid],
                                              m_start, task.duration, capacity[wid])
                    nxt = _align_window(problem.windows, max(m_start, o_start), task.duration)
                    if nxt is None:
                        cand = None
                        break
                    if nxt == cand:
                        break
                    cand = nxt
                if cand is None or cand + task.duration > problem.horizon:
                    continue
                finish = cand + task.duration
                load = len(machine_blocks[mid])
                # 首选设备优先：补位等级按 60 分钟/级计入成本
                score = (finish + penalty * 60, load, mid, wid)
                if best is None or score < best[0]:
                    best = (score, mid, wid, cand, finish)
            if best is None:
                unscheduled.append({"task": task.key, "reason": "视野内无满足日历与资源的可用时段"})
                for successor in tasks_by_order[oid]:
                    if successor.seq > task.seq and successor.key not in fixed_keys:
                        unscheduled.append({"task": successor.key, "reason": f"前道 {task.key} 未排入，不能跳序"})
                break
            _, mid, wid, start, finish = best
            machine_blocks[mid].append((start, finish))
            operator_busy[wid].append((start, finish))
            assignments[task.key] = {
                "machine_id": mid,
                "operator_id": wid,
                "start": start,
                "end": finish,
                "frozen": False,
            }
            chain_end = finish

    elapsed = time.perf_counter() - started
    return {
        "assignments": assignments,
        "unscheduled": unscheduled,
        "status": "HEURISTIC",
        "solver": "list-scheduling",
        "solve_seconds": round(elapsed, 3),
        "objective": {},
    }
