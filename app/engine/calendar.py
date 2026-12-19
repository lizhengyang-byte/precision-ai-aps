"""工厂日历：把自然时间映射为「可生产工时」坐标。

v2 变更（对齐真实车间）：
- 六天工作制（周一~周六），设备按 24H/天 计产能；
- 人员可用 20H/天（两班 08:00-18:00 / 18:00-次日 04:00），每日 04:00-08:00 为无人窗口，
  以操作工不可用区间参与约束（保守口径：默认不排「无人化连续加工」）。
- 排产引擎全部在「可生产分钟」坐标下计算，输出时换算回自然时间，避免周日空洞影响建模。
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Iterable


class ShopCalendar:
    """连续工作日历：内部把每个工作日切成若干连续工作段。"""

    def __init__(
        self,
        start: datetime,
        days: int = 45,
        workday_windows: list[tuple[int, int]] | None = None,
        workdays: Iterable[int] = (0, 1, 2, 3, 4, 5),
    ) -> None:
        self.start = start.replace(second=0, microsecond=0)
        self.workdays = set(workdays)
        # 默认设备日历：全天 24H
        self.windows = workday_windows or [(0, 24 * 60)]
        self.days = max(0, int(days))
        self.segments: list[tuple[int, int, datetime, datetime]] = []
        total = 0
        base: date = self.start.date()
        for i in range(self.days):
            d = base + timedelta(days=i)
            if d.weekday() not in self.workdays:
                continue
            for a, b in self.windows:
                wall_start = datetime.combine(d, time()) + timedelta(minutes=a)
                wall_end = datetime.combine(d, time()) + timedelta(minutes=b)
                if wall_end <= self.start:
                    continue
                if wall_start < self.start:
                    wall_start = self.start
                minutes = int((wall_end - wall_start).total_seconds() // 60)
                if minutes <= 0:
                    continue
                self.segments.append((total, total + minutes, wall_start, wall_end))
                total += minutes
        self.total_minutes = total

    # ------------------------------------------------------------------ 坐标转换
    def to_wm(self, moment: datetime) -> int:
        """自然时间 -> 可生产分钟（落在非工作时间为该段结束点）。"""
        if moment <= self.start:
            return 0
        if not self.segments:
            return 0
        for start_wm, end_wm, wall_start, wall_end in self.segments:
            if wall_start <= moment < wall_end:
                return start_wm + int((moment - wall_start).total_seconds() // 60)
            if moment < wall_start:
                return start_wm
        last_end_wm, _, _, last_wall_end = self.segments[-1]
        return last_end_wm + int((moment - last_wall_end).total_seconds() // 60)

    def to_datetime(self, wm: float) -> datetime:
        """可生产分钟 -> 自然时间。"""
        if not self.segments:
            return self.start
        wm = max(0, int(wm))
        for start_wm, end_wm, wall_start, wall_end in self.segments:
            if wm < end_wm:
                return wall_start + timedelta(minutes=wm - start_wm)
        last_end_wm, _, _, last_wall_end = self.segments[-1]
        return last_wall_end + timedelta(minutes=wm - last_end_wm)

    def block(self, begin: datetime, finish: datetime) -> tuple[int, int]:
        """把自然时间区间转成不可用区间（用于设备故障、请假等）。"""
        return self.to_wm(begin), max(self.to_wm(begin) + 1, self.to_wm(finish))

    def available_minutes(self, work_centers: int = 1) -> int:
        return self.total_minutes * work_centers

    # ------------------------------------------------------------------ 人员无人窗口
    def unattended_gap_blocks(self, gap_start: int = 4 * 60, gap_end: int = 8 * 60) -> list[tuple[int, int]]:
        """每日 04:00-08:00 无人窗口，转为可生产分钟下的不可用区间（用于人员约束）。"""
        blocks: list[tuple[int, int]] = []
        base: date = self.start.date()
        for i in range(self.days):
            d = base + timedelta(days=i)
            # 无人窗口按自然日生成，不能用工作段数量推算日期（周日没有 segment）。
            b = datetime.combine(d, time()) + timedelta(minutes=gap_start)
            e = datetime.combine(d, time()) + timedelta(minutes=gap_end)
            if e <= self.start:
                continue
            if b < self.start:
                b = self.start
            # 非工作日、非零点起始和自定义班次下，自然时间差不是生产分钟。
            # 只截取无人窗口与真实工作段的重叠部分，再沿该段生产坐标换算。
            for seg_start, _, wall_start, wall_end in self.segments:
                overlap_start = max(b, wall_start)
                overlap_end = min(e, wall_end)
                if overlap_end <= overlap_start:
                    continue
                bs = seg_start + int((overlap_start - wall_start).total_seconds() // 60)
                es = seg_start + int((overlap_end - wall_start).total_seconds() // 60)
                blocks.append((bs, es))
        return blocks
