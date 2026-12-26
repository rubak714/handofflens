"""HandoffLens: where work waits between teams."""

import os

import streamlit as st

from handofflens import analysis, charts

st.set_page_config(page_title="HandoffLens", page_icon="🔎", layout="wide")
st.html(
    "<style>.stApp {background: #f6f7f9}"
    "[data-testid='stVerticalBlock'][class*='st-key-card'] {background: white}</style>"
)


@st.cache_data
def events(path):
    return analysis.load(path)


@st.cache_data
def all_steps(path):
    return analysis.add_steps(events(path))


def section(icon: str, color: str, title: str, note: str) -> None:
    st.subheader(f":{color}[:material/{icon}:] {title}")
    st.caption(note)


def table(df) -> None:
    with st.expander("View as table"):
        st.dataframe(df, hide_index=True, width="stretch")


LOG = os.environ.get("HANDOFFLENS_LOG", analysis.DATA)  # your own event log, if you have one
steps = all_steps(LOG)

st.title("Where work waits between teams")

with st.container(border=True, key="card-waits"):
    section(
        "hourglass_bottom",
        "orange",
        "A few forgotten cases hold most of the waiting",
        "Working hours from a handoff to the next update",
    )
    waits = analysis.by_wait(steps)
    st.altair_chart(charts.wait_bars(waits), width="stretch")
    table(waits)

left, right = st.columns(2, gap="medium")
with left, st.container(border=True, key="card-handoffs"):
    section(
        "sync_alt",
        "blue",
        "More handoffs, longer open",
        "Median calendar days. Hard cases also move more, so this alone proves no cause",
    )
    handoffs = analysis.by_handoffs(analysis.case_table(steps))
    st.altair_chart(charts.handoff_bars(handoffs), width="stretch")
    table(handoffs)

with right, st.container(border=True, key="card-time"):
    section(
        "timelapse",
        "violet",
        "Where the open time goes",
        "Calendar hours from the first event until the case is resolved",
    )
    parts = analysis.where_time_goes(steps)
    st.altair_chart(charts.time_split(parts), width="stretch")
    table(parts.rename_axis("part").reset_index())

left, right = st.columns(2, gap="medium")
with left, st.container(border=True, key="card-teams"):
    section(
        "groups",
        "orange",
        "Where incoming work waits",
        f"Working hours beyond the {analysis.TARGET_HOURS} hour target, by receiving team",
    )
    teams = analysis.pickups(steps, ["team"])
    st.altair_chart(charts.team_bars(teams.head(10)), width="stretch")
    table(teams)

with right, st.container(border=True, key="card-routes"):
    section(
        "undo",
        "red",
        "Which handoffs do not stick",
        "Share sent straight back, between the busiest teams (routes with 20 handoffs or more)",
    )
    grid = analysis.route_grid(steps)
    st.altair_chart(charts.route_heatmap(grid), width="stretch")
    table(grid)
