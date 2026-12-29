"""The numbers of one week, as they were known at the end of that week."""

import pandas as pd

from .analysis import STUCK_HOURS, TARGET_HOURS, add_steps, pickups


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
    value, before = round(value, 2), [round(v, 2) for v in before]  # as the reader sees them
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


def decisions(log: pd.DataFrame, week: str) -> list[dict]:
    """Up to three things to decide, from the last four weeks. Each has an owner and a number."""
    start, end = week_bounds(week)
    steps = add_steps(log, as_of=end)
    recent = steps[steps["time"] >= start - pd.Timedelta(weeks=3)]
    found = []

    stuck = stuck_cases(log, week)
    if len(stuck):
        holders = stuck["team"].value_counts().head(3)
        found.append(
            {
                "ask": f"Clear the stuck list, starting with {listed(holders)}",
                "owner": "The leads of these teams",
                "metric": f"Stuck handoffs, now {len(stuck)}",
            }
        )

    teams = pickups(recent, ["team"])
    teams = teams[teams["handoffs"] >= 40].sort_values("on_time")
    if len(teams):
        slow = teams.iloc[0]
        found.append(
            {
                "ask": f"Agree with {slow['team']} on who watches its incoming queue",
                "owner": f"Lead of {slow['team']}",
                "metric": f"Picked up within {TARGET_HOURS} hours, now {slow['on_time']:.0%}",
            }
        )

    routes = pickups(recent, ["from_team", "team"])
    routes = routes[routes["handoffs"] >= 20].assign(
        bounced=lambda r: (r["handoffs"] * r["sent_back"]).round().astype(int)
    )
    if len(routes) and routes["bounced"].max() > 0:
        route = routes.sort_values("bounced").iloc[-1]
        found.append(
            {
                "ask": f"Write down what {route['team']} needs before {route['from_team']} "
                "hands a case over",
                "owner": f"Leads of {route['from_team']} and {route['team']}",
                "metric": f"Sent straight back, now {route['bounced']} of {route['handoffs']}",
            }
        )
    return found


def listed(counts: pd.Series) -> str:
    return ", ".join(f"{team} ({count})" for team, count in counts.items())


def day_name(day: pd.Timestamp) -> str:
    return f"{day.day} {day:%B}"


def weekly_kpis(log: pd.DataFrame, week: str) -> pd.DataFrame:
    """Five consecutive snapshots as of each Sunday. Rates are fractions."""
    start, end = week_bounds(week)
    if not log["time"].between(start, end, inclusive="left").any():
        raise ValueError(f"the log has no events in {week}")
    before = [week_name(start - pd.Timedelta(weeks=n)) for n in (4, 3, 2, 1)]
    if week_bounds(before[0])[0] < log["time"].min().normalize():
        raise ValueError(f"{week} has fewer than four full weeks before it to compare with")
    return pd.DataFrame([{"week": name, **week_numbers(log, name)} for name in [*before, week]])


def write_brief(log: pd.DataFrame, week: str) -> str:
    return render_brief(log, weekly_kpis(log, week))


def render_brief(log: pd.DataFrame, snapshots: pd.DataFrame) -> str:
    """Use the same numbers for the Markdown brief and CSV download."""
    *past, now = snapshots.to_dict("records")
    week = now["week"]
    start, end = week_bounds(week)

    def row(label, key, show, more_is_better=None):
        values = [numbers[key] for numbers in past]
        judged = "" if more_is_better is None else verdict(now[key], values, more_is_better)
        normal = f"{show(min(values))} to {show(max(values))}"
        return f"| {label} | **{show(now[key])}** | {normal} | {judged} |"

    count, percent = "{:,}".format, "{:.0%}".format
    stuck = stuck_cases(log, week)
    asks = decisions(log, week)
    lines = [
        f"# Handoff brief, week {start:%V} of {start:%G}",
        "",
        f"{day_name(start)} to {day_name(end - pd.Timedelta(days=1))} {end:%Y}",
        "",
        f"**In one sentence:** work changed teams {now['handoffs']:,} times, "
        f"{now['on_time']:.0%} was picked up within {TARGET_HOURS} working hours, "
        f"and {now['stuck']} cases are stuck.",
        "",
        "## 📊 The week in numbers",
        "",
        "| | This week | Last four weeks | |",
        "|---|---:|---:|---|",
        row("New cases", "new", count),
        row("Handoffs between teams", "handoffs", count),
        row(f"Picked up within {TARGET_HOURS} working hours", "on_time", percent, True),
        row("Came back to a team that had it before", "returned", percent, False),
        row(f"Stuck for more than {STUCK_HOURS} working hours", "stuck", count, False),
        "",
        "## ✋ To decide this week",
        "",
        "| | Decision | Owner | How we will know |",
        "|---|---|---|---|",
        *[
            f"| {n} | {ask['ask']} | {ask['owner']} | {ask['metric']} |"
            for n, ask in enumerate(asks, start=1)
        ],
        "",
        "## 🧊 Waiting the longest",
        "",
        "| Case | Priority | From | Now with | Working hours |",
        "|---|---|---|---|---:|",
        *[
            f"| {c.case} | {c.priority} | {c.from_team} | {c.team} | {c.work_hours:,.0f} |"
            for c in stuck.head(5).itertuples()
        ],
        "",
        "## 🔍 Read with care",
        "",
        "- A wait ends with the next update in the log. Work nobody wrote down looks like waiting.",
        "- Numbers inside the range of the last four weeks are called normal, even if they moved.",
        "- A slow pickup says where to ask, not who is to blame.",
    ]
    return "\n".join(lines) + "\n"
