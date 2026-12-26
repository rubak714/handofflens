"""Altair charts. Orange is waiting, blue is handoffs, red shades are cases sent back."""

import altair as alt
import pandas as pd

BLUE = "#257de0"
ORANGE = "#f47230"
GREEN = "#00b894"
VIOLET = "#6a4ce2"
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
        x=alt.X("wait:N", sort=list(table["wait"]), title=None, axis=alt.Axis(labelAngle=0)),
        xOffset=alt.XOffset("share:N", sort=list(names.values())),
        y=alt.Y("part:Q", title=None, axis=alt.Axis(format="%", tickCount=5)),
        tooltip=["wait", "share", alt.Tooltip("part:Q", format=".1%", title="part")],
    )
    bars = base.mark_bar(size=22, cornerRadiusEnd=4).encode(
        color=alt.Color(
            "share:N",
            scale=alt.Scale(domain=list(names.values()), range=[BLUE, ORANGE]),
        )
    )
    labels = base.mark_text(dy=-8, color=INK, fontSize=12).encode(
        text=alt.Text("part:Q", format=".0%")
    )
    return _style((bars + labels).properties(height=300))
