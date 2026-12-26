"""Altair charts. Orange is waiting, blue is handoffs, red shades are cases sent back."""

import altair as alt
import pandas as pd

BLUE = "#257de0"
ORANGE = "#f47230"
GREEN = "#00b894"
VIOLET = "#6a4ce2"
RED = "#ec4647"
WARM_RAMP = ["#fdebdf", "#f9b48d", "#f47230", "#b94a12", "#7a2d06"]
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def _style(chart: alt.Chart) -> alt.Chart:
    return (
        chart.configure_view(stroke=None)
        .configure_axis(
            labelColor=MUTED,
            titleColor=MUTED,
            titleFontWeight="normal",
            gridColor=GRID,
            domainColor=GRID,
            ticks=False,
            labelPadding=6,
            labelFontSize=12,
            titleFontSize=12,
        )
        .configure_legend(
            labelColor=MUTED, title=None, orient="top", labelFontSize=12, labelLimit=400
        )
    )


def wait_bars(table: pd.DataFrame) -> alt.Chart:
    names = {"share_of_handoffs": "Share of handoffs", "share_of_waiting": "Share of all waiting"}
    long = table.rename(columns=names).melt("wait", var_name="share", value_name="part")
    base = alt.Chart(long).encode(
        x=alt.X(
            "wait:N",
            sort=list(table["wait"]),
            title=None,
            axis=alt.Axis(labelAngle=0),
            scale=alt.Scale(paddingInner=0.65, paddingOuter=0.3),
        ),
        xOffset=alt.XOffset("share:N", sort=list(names.values())),
        y=alt.Y("part:Q", title=None, axis=alt.Axis(format="%", tickCount=5)),
        tooltip=["wait", "share", alt.Tooltip("part:Q", format=".1%", title="part")],
    )
    bars = base.mark_bar(size=19, cornerRadiusEnd=4).encode(
        color=alt.Color(
            "share:N",
            scale=alt.Scale(domain=list(names.values()), range=[BLUE, ORANGE]),
        )
    )
    labels = base.mark_text(dy=-8, color=INK, fontSize=12).encode(
        text=alt.Text("part:Q", format=".0%")
    )
    return _style((bars + labels).properties(height=300))


def handoff_bars(table: pd.DataFrame) -> alt.Chart:
    table = table.assign(
        days=table["median_hours"] / 24,
        label=[f"{h * 60:.0f} min" if h < 1 else f"{h / 24:.1f}" for h in table["median_hours"]],
    )
    base = alt.Chart(table).encode(
        x=alt.X("handoffs:N", title="Handoffs in one case", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("days:Q", title="Typical open time in days"),
        tooltip=[
            "handoffs",
            alt.Tooltip("cases:Q", format=","),
            alt.Tooltip("median_hours:Q", format=",.1f", title="median hours open"),
        ],
    )
    bars = base.mark_bar(size=24, cornerRadiusEnd=4, color=BLUE)
    labels = base.mark_text(dy=-8, color=INK, fontSize=12).encode(text="label:N")
    return _style((bars + labels).properties(height=280))


def time_split(parts: pd.Series) -> alt.Chart:
    order = [
        "Handed over, not picked up yet",
        "With a team, after the first look",
        "Waiting for the requester or a supplier",
    ]
    table = (parts / parts.sum()).reindex(order).fillna(0)
    table = table.rename_axis("part").reset_index(name="share")
    base = alt.Chart(table).encode(
        y=alt.Y("part:N", sort=order, title=None, axis=alt.Axis(labelLimit=260)),
        x=alt.X("share:Q", title="Share of all open hours", axis=alt.Axis(format="%", tickCount=5)),
        tooltip=["part", alt.Tooltip("share:Q", format=".1%")],
    )
    bars = base.mark_bar(size=24, cornerRadiusEnd=4).encode(
        color=alt.Color(
            "part:N", scale=alt.Scale(domain=order, range=[ORANGE, BLUE, VIOLET]), legend=None
        )
    )
    labels = base.mark_text(dx=8, align="left", color=INK, fontSize=12).encode(
        text=alt.Text("share:Q", format=".0%")
    )
    return _style((bars + labels).properties(height=280))


def team_bars(teams: pd.DataFrame) -> alt.Chart:
    base = alt.Chart(teams).encode(
        y=alt.Y("team:N", sort=None, title=None),
        x=alt.X("hours_over_target:Q", title="Working hours beyond the target"),
        tooltip=[
            "team",
            alt.Tooltip("handoffs:Q", format=",", title="handoffs received"),
            alt.Tooltip("on_time:Q", format=".0%", title="picked up on time"),
            alt.Tooltip("stuck:Q", format=",", title="stuck for two days"),
            alt.Tooltip("hours_over_target:Q", format=",.0f", title="hours beyond the target"),
        ],
    )
    bars = base.mark_bar(size=18, cornerRadiusEnd=4, color=ORANGE)
    labels = base.mark_text(dx=6, align="left", color=INK, fontSize=12).encode(
        text=alt.Text("hours_over_target:Q", format=",.0f")
    )
    return _style((bars + labels).properties(height=340))


def route_heatmap(grid: pd.DataFrame, fewest: int = 20) -> alt.Chart:
    """Routes with fewer handoffs than `fewest` stay empty: a share of 3 cases means nothing."""
    grid = grid[grid["handoffs"] >= fewest]
    base = alt.Chart(grid).encode(
        x=alt.X("team:N", title="Given to", axis=alt.Axis(labelAngle=-40)),
        y=alt.Y("from_team:N", title="Given by"),
        tooltip=[
            alt.Tooltip("from_team:N", title="given by"),
            alt.Tooltip("team:N", title="given to"),
            alt.Tooltip("handoffs:Q", format=","),
            alt.Tooltip("sent_back:Q", format=".0%", title="sent straight back"),
        ],
    )
    cells = base.mark_rect(cornerRadius=3, stroke="white", strokeWidth=2).encode(
        color=alt.Color(
            "sent_back:Q",
            scale=alt.Scale(range=WARM_RAMP, domain=[0, 0.2, 0.4, 0.6, 0.8], clamp=True),
            legend=alt.Legend(format="%", gradientLength=220),
        )
    )
    labels = base.mark_text(fontSize=12).encode(
        text=alt.Text("sent_back:Q", format=".0%"),
        color=alt.condition("datum.sent_back > 0.45", alt.value("white"), alt.value(INK)),
    )
    return _style((cells + labels).properties(height=340))


def week_line(weeks: pd.DataFrame, average: float) -> alt.Chart:
    mondays = [day.isoformat() for day in weeks["week"].iloc[::3]]
    base = alt.Chart(weeks).encode(
        x=alt.X(
            "week:T",
            title="Week starting on",
            axis=alt.Axis(format="%-d %b", grid=False, values=mondays),
        ),
        y=alt.Y(
            "on_time:Q",
            title="Picked up on time",
            scale=alt.Scale(domain=[0, 1]),
            axis=alt.Axis(format="%", tickCount=5),
        ),
        tooltip=[
            alt.Tooltip("week:T", format="%-d %B %Y"),
            alt.Tooltip("handoffs:Q", format=","),
            alt.Tooltip("on_time:Q", format=".1%", title="on time"),
        ],
    )
    area = base.mark_area(color=GREEN, opacity=0.1)
    line = base.mark_line(color=GREEN, strokeWidth=2)
    points = base.mark_point(color=GREEN, size=70, filled=True, stroke="white", strokeWidth=2)
    points = points.encode(opacity=alt.value(1))
    rule = alt.Chart(pd.DataFrame({"average": [average]})).mark_rule(
        color=MUTED, strokeDash=[6, 4], strokeWidth=1.5
    )
    return _style((area + rule.encode(y="average:Q") + line + points).properties(height=300))


def cost_bars(result: dict) -> alt.Chart:
    table = pd.DataFrame(
        {
            "part": ["Extra work for the teams", "Lost time of the requesters"],
            "euros": [result["handling"], result["waiting"]],
        }
    )
    base = alt.Chart(table).encode(
        y=alt.Y("part:N", title=None, axis=alt.Axis(labelLimit=220)),
        x=alt.X("euros:Q", title="Euros", axis=alt.Axis(format="~s", tickCount=5)),
        tooltip=["part", alt.Tooltip("euros:Q", format=",.0f")],
    )
    bars = base.mark_bar(size=24, cornerRadiusEnd=4, color=VIOLET)
    labels = base.mark_text(dx=8, align="left", color=INK, fontSize=12).encode(
        text=alt.Text("euros:Q", format=",.0f")
    )
    return _style((bars + labels).properties(height=200))
