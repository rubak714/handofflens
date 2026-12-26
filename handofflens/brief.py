"""The numbers of one week, as they were known at the end of that week."""

import pandas as pd

from .analysis import STUCK_HOURS, TARGET_HOURS, add_steps


def week_bounds(week: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    """'2016-W19' starts on Monday 9 May 2016 and ends seven days later."""
    start = pd.to_datetime(week + "-1", format="%G-W%V-%u")
    return start, start + pd.Timedelta(days=7)


def week_name(day: pd.Timestamp) -> str:
    return day.strftime("%G-W%V")


def week_numbers(log: pd.DataFrame, week: str) -> dict:
    start, end = week_bounds(week)
    steps = add_steps(log, as_of=end)
    this_week = steps[steps["time"] >= start]
    waits = this_week[this_week["pickup"]]
    # A handoff from Friday evening that nobody has seen yet is neither on time nor late.
    decided = waits[waits["seen_again"] | (waits["work_hours"] > TARGET_HOURS)]
    first = steps.groupby("case")["time"].transform("first") == steps["time"]
    return {
        "new": this_week.loc[first[this_week.index], "case"].nunique(),
        "handoffs": int(this_week["handoff"].sum()),
        "on_time": (decided["work_hours"] <= TARGET_HOURS).mean(),
        "returned": this_week.loc[this_week["handoff"], "returned"].mean(),
        "stuck": len(stuck_cases(log, week)),
    }


def verdict(value: float, before: list[float], more_is_better: bool) -> str:
    """Only a value outside the range of the weeks before counts as a change."""
    if min(before) <= value <= max(before):
        return "➖ normal"
    better = (value > max(before)) == more_is_better
    return "✅ better" if better else "⚠️ worse"


def stuck_cases(log: pd.DataFrame, week: str) -> pd.DataFrame:
    """Handoffs nobody has touched for two working days, longest first."""
    steps = add_steps(log, as_of=week_bounds(week)[1])
    stuck = steps[steps["pickup"] & ~steps["seen_again"] & (steps["work_hours"] > STUCK_HOURS)]
    columns = ["case", "priority", "from_team", "team", "time", "work_hours"]
    return stuck.sort_values("work_hours", ascending=False)[columns].reset_index(drop=True)
