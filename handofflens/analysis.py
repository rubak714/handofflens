"""Find where work waits between teams.

An event log has one row per update: case, time, team, state (open, waiting or done), type and
priority. A handoff is an update where the team changed. The wait after a handoff runs until
the next update of any kind, because that is the first sign that somebody looked at it.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).parent.parent / "data" / "events.csv.gz"

DAY_START, DAY_END = 8, 18  # working day, Monday to Friday (an assumption)
TARGET_HOURS = 4  # a handoff should be picked up within this many working hours
STUCK_HOURS = 20  # two working days without any update after a handoff


@dataclass(frozen=True)
class Costs:
    """Assumptions, not measurements. The log holds no money at all."""

    handling_minutes: float = 10  # effort to pass a case on and read into it again
    handling_rate: float = 58.5  # euros per hour, IT sector, Germany 2025 (Destatis)
    lost_share: float = 0.05  # part of a requester's working hour lost while they wait
    requester_rate: float = 45.0  # euros per hour, all sectors, Germany 2025 (Destatis)
    longest_wait: float = 20  # after two working days, people have found another way


LOW = Costs(handling_minutes=5, lost_share=0.02)
BASE = Costs()
HIGH = Costs(handling_minutes=20, lost_share=0.10)


COLUMNS = ["case", "time", "team", "state", "type", "priority"]


def load(path=DATA) -> pd.DataFrame:
    log = pd.read_csv(path)
    missing = [name for name in COLUMNS if name not in log]
    if missing:
        raise ValueError(f"the log needs these columns too: {', '.join(missing)}")
    log["time"] = pd.to_datetime(log["time"])
    unknown = set(log["state"]) - {"open", "waiting", "done"}
    if unknown:
        raise ValueError(f"state must be open, waiting or done, found: {sorted(unknown)}")
    return log


def working_hours(start: pd.Series, end: pd.Series) -> pd.Series:
    """Hours between two times that fall inside the working week."""

    def since_epoch(t: pd.Series) -> np.ndarray:
        days = t.to_numpy().astype("datetime64[D]")
        full_days = np.busday_count(np.datetime64("1970-01-01"), days)
        hour = (t - t.dt.normalize()).dt.total_seconds() / 3600
        today = (hour.clip(DAY_START, DAY_END) - DAY_START).where(t.dt.day_of_week < 5, 0)
        return full_days * (DAY_END - DAY_START) + today.to_numpy()

    return pd.Series(since_epoch(end) - since_epoch(start), index=start.index)


def add_steps(log: pd.DataFrame, as_of: pd.Timestamp | None = None) -> pd.DataFrame:
    """One row per update, with how long the case then sat and whether it changed team.

    With `as_of`, later events are ignored, so a weekly brief knows only what was
    known that week.
    """
    if as_of is not None:
        log = log[log["time"] < as_of]
    steps = log.sort_values(["case", "time"], kind="stable").reset_index(drop=True)
    cases = steps.groupby("case")
    # A missing team means nobody recorded a change, so the last known team still has it.
    steps["team"] = cases["team"].ffill()
    steps["from_team"] = steps.groupby("case")["team"].shift()
    steps["handoff"] = steps["from_team"].notna() & (steps["team"] != steps["from_team"])
    seen = steps.dropna(subset="team").duplicated(["case", "team"])
    steps["returned"] = steps["handoff"] & seen.reindex(steps.index, fill_value=False)

    # Sent back: the very next handoff returns the case to the team that gave it away.
    handoffs = steps[steps["handoff"]]
    next_team = handoffs.groupby("case")["team"].shift(-1)
    steps["sent_back"] = (next_team == handoffs["from_team"]).reindex(steps.index, fill_value=False)

    following = cases["time"].shift(-1)
    steps["seen_again"] = following.notna()
    steps["until"] = following.fillna(as_of if as_of is not None else steps["time"])
    steps["hours"] = (steps["until"] - steps["time"]).dt.total_seconds() / 3600
    steps["work_hours"] = working_hours(steps["time"], steps["until"])
    # Waiting for a requester or a supplier is not a slow pickup, and finished work does not wait.
    steps["pickup"] = steps["handoff"] & (steps["state"] == "open")
    return steps


def case_table(steps: pd.DataFrame) -> pd.DataFrame:
    """One row per case. Open hours leave out time spent resolved or closed."""
    open_steps = steps[steps["state"] != "done"]
    return pd.DataFrame(
        {
            "opened": steps.groupby("case")["time"].first(),
            "type": steps.groupby("case")["type"].first(),
            "priority": steps.groupby("case")["priority"].first(),
            "first_team": steps.groupby("case")["team"].first(),
            "last_team": steps.groupby("case")["team"].last(),
            "handoffs": steps.groupby("case")["handoff"].sum(),
            "returns": steps.groupby("case")["returned"].sum(),
            "open_hours": open_steps.groupby("case")["hours"].sum(),
        }
    ).fillna({"open_hours": 0})


def by_handoffs(cases: pd.DataFrame) -> pd.DataFrame:
    label = cases["handoffs"].clip(upper=5).map(lambda n: "5 or more" if n == 5 else str(n))
    return (
        cases.groupby(label.rename("handoffs"))
        .agg(cases=("open_hours", "size"), median_hours=("open_hours", "median"))
        .reset_index()
    )


def like_for_like(cases: pd.DataFrame) -> dict:
    """Median open hours with and without a handoff, within the same type and priority.

    Hard cases get passed around more, so the raw gap overstates what handoffs do.
    """
    moved = cases["handoffs"] > 0
    groups = cases.assign(moved=moved).groupby(["type", "priority", "moved"])["open_hours"]
    table = groups.agg(["size", "median"]).unstack("moved")
    table = table[(table["size"] >= 10).all(axis=1)]
    weight = table["size"][True]
    return {
        "raw_without": cases.loc[~moved, "open_hours"].median(),
        "raw_with": cases.loc[moved, "open_hours"].median(),
        "matched_without": float(np.average(table["median"][False], weights=weight)),
        "matched_with": float(np.average(table["median"][True], weights=weight)),
        "groups": len(table),
        "groups_slower": int((table["median"][True] > table["median"][False]).sum()),
        "moved_cases": int(weight.sum()),
    }


def where_time_goes(steps: pd.DataFrame) -> pd.Series:
    """Every open hour, split by what the case was doing."""
    live = steps[steps["state"] != "done"]
    part = np.select(
        [live["state"] == "waiting", live["pickup"]],
        ["Waiting for the requester or a supplier", "Handed over, not picked up yet"],
        "With a team, after the first look",
    )
    return live["hours"].groupby(part).sum()


def by_wait(steps: pd.DataFrame) -> pd.DataFrame:
    """Do many short waits add up, or do a few long ones?"""
    waits = steps.loc[steps["pickup"], "work_hours"]
    names = [
        "up to 1 hour",
        "1 to 4 hours",
        "4 to 10 hours",
        "1 to 2 days",
        "2 to 5 days",
        "over 1 week",
    ]
    bucket = pd.cut(waits, [-1, 1, 4, 10, 20, 50, np.inf], labels=names)
    table = waits.groupby(bucket, observed=False).agg(["size", "sum"])
    table = (table / table.sum()).fillna(0)
    table.columns = ["share_of_handoffs", "share_of_waiting"]
    return table.rename_axis("wait").reset_index()


def pickups(steps: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Waiting after handoffs, grouped for example by route or by receiving team."""
    waits = steps[steps["pickup"]]
    return (
        waits.assign(
            over=(waits["work_hours"] - TARGET_HOURS).clip(lower=0),
            on_time=waits["work_hours"] <= TARGET_HOURS,
            stuck=waits["work_hours"] > STUCK_HOURS,
        )
        .groupby(by)
        .agg(
            handoffs=("handoff", "size"),
            returned=("returned", "mean"),
            sent_back=("sent_back", "mean"),
            median_hours=("work_hours", "median"),
            on_time=("on_time", "mean"),
            work_hours=("work_hours", "sum"),
            hours_over_target=("over", "sum"),
            stuck=("stuck", "sum"),
        )
        .sort_values("hours_over_target", ascending=False)
        .reset_index()
    )


def cost(steps: pd.DataFrame, costs: Costs = BASE) -> dict:
    handling = steps["handoff"].sum() * costs.handling_minutes / 60 * costs.handling_rate
    waited = steps.loc[steps["pickup"], "work_hours"].clip(upper=costs.longest_wait).sum()
    waiting = waited * costs.lost_share * costs.requester_rate
    return {"handling": handling, "waiting": waiting, "total": handling + waiting}


def routing_test(cases: pd.DataFrame, split: str, min_share=0.7, min_cases=20) -> dict:
    """Would "send this type straight to its usual team" have worked?

    Learn the usual final team from cases opened before `split`, then try it on later ones.
    """
    cases = cases.dropna(subset=["first_team", "last_team"])
    past, later = cases[cases["opened"] < split], cases[cases["opened"] >= split]
    teams = past.groupby("type")["last_team"]
    rules = pd.DataFrame(
        {
            "usual": teams.agg(lambda t: t.value_counts().index[0]),
            "share": teams.agg(lambda t: t.value_counts(normalize=True).iloc[0]),
            "n": teams.size(),
        }
    )
    rules = rules[(rules["share"] >= min_share) & (rules["n"] >= min_cases)]
    tried = later.merge(rules, left_on="type", right_index=True)
    rerouted = tried[tried["first_team"] != tried["usual"]]
    return {
        "later_cases": len(later),
        "later_moved": int((later["first_team"] != later["last_team"]).sum()),
        "rules": len(rules),
        "rerouted": len(rerouted),
        "fixed": int((rerouted["usual"] == rerouted["last_team"]).sum()),
        "broken": int((rerouted["first_team"] == rerouted["last_team"]).sum()),
    }


def alert_test(steps: pd.DataFrame, weeks: int, limits=(10, 20, 30, 50)) -> pd.DataFrame:
    """What if somebody were told about every handoff that sat for this long?

    The hours after the alert are the most it could save, if every alert worked at once.
    """
    waits = steps.loc[steps["pickup"], "work_hours"]
    rows = [
        {
            "limit": limit,
            "alerts": int((waits > limit).sum()),
            "alerts_per_week": (waits > limit).sum() / weeks,
            "waiting_after_alert": (waits - limit).clip(lower=0).sum() / waits.sum(),
        }
        for limit in limits
    ]
    return pd.DataFrame(rows)


def route_grid(steps: pd.DataFrame, size: int = 9) -> pd.DataFrame:
    """How often a handoff is sent straight back, between the busiest teams."""
    handoffs = steps[steps["handoff"]]
    busiest = pd.concat([handoffs["from_team"], handoffs["team"]]).value_counts().index[:size]
    between = handoffs[handoffs["from_team"].isin(busiest) & handoffs["team"].isin(busiest)]
    return (
        between.groupby(["from_team", "team"])
        .agg(handoffs=("handoff", "size"), sent_back=("sent_back", "mean"))
        .reset_index()
    )


def headline(steps: pd.DataFrame) -> dict:
    waits = steps[steps["pickup"]]
    return {
        "handoffs": int(steps["handoff"].sum()),
        "on_time": (waits["work_hours"] <= TARGET_HOURS).mean(),
        "median_hours": waits["work_hours"].median(),
        "returned": steps.loc[steps["handoff"], "returned"].mean(),
        "stuck": int((waits["work_hours"] > STUCK_HOURS).sum()),
    }


def by_week(steps: pd.DataFrame) -> pd.DataFrame:
    """Leaves out the end of the log, where no new cases arrive and only old ones are left."""

    def monday(rows: pd.DataFrame) -> pd.Series:
        return rows["time"].dt.to_period("W").dt.start_time.rename("week")

    waits = steps[steps["pickup"]].assign(on_time=lambda w: w["work_hours"] <= TARGET_HOURS)
    first = steps.drop_duplicates("case")
    table = waits.groupby(monday(waits)).agg(
        handoffs=("on_time", "size"), on_time=("on_time", "mean")
    )
    table["new_cases"] = first.groupby(monday(first)).size()
    return table[table["new_cases"] >= table["new_cases"].median() / 2].reset_index()
