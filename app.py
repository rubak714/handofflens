"""HandoffLens: where work waits between teams."""

import os

import streamlit as st

from handofflens import analysis, brief, charts

st.set_page_config(page_title="HandoffLens", page_icon="🔎", layout="wide")
TILE_COLORS = [charts.BLUE, charts.GREEN, charts.GREEN, charts.RED, charts.ORANGE, charts.VIOLET]
# White cards on a light page, and a coloured edge on each headline number.
st.html(
    "<style>.stApp {background: #f6f7f9}"
    "[data-testid='stVerticalBlock'][class*='st-key-card'] {background: white}"
    + "".join(
        f".st-key-tile{i} {{background: white; border-radius: 8px; padding: 12px 16px;"
        f" border-top: 4px solid {color}}}"
        for i, color in enumerate(TILE_COLORS)
    )
    + "</style>"
)


@st.cache_data
def events(path):
    return analysis.load(path)


@st.cache_data
def all_steps(path):
    return analysis.add_steps(events(path))


@st.cache_data
def one_brief(path, week):
    log = events(path)
    snapshots = brief.weekly_kpis(log, week)
    return brief.render_brief(log, snapshots), snapshots


def section(icon: str, color: str, title: str, note: str) -> None:
    st.subheader(f":{color}[:material/{icon}:] {title}")
    st.caption(note)


def table(df) -> None:
    with st.expander("View as table"):
        st.dataframe(df, hide_index=True, width="stretch")


def weekly_brief(path) -> None:
    weeks = analysis.by_week(all_steps(path))["week"].iloc[4:]
    if weeks.empty:
        st.info("A brief needs at least four busy weeks before it.")
        return
    names = [brief.week_name(day) for day in weeks]
    week = st.selectbox("Week", names, index=len(names) - 1)
    text, snapshots = one_brief(path, week)
    stuck = brief.stuck_cases(events(path), week)
    left, right = st.columns(2)
    left.download_button("Download the brief", text, file_name=f"brief-{week}.md", width="stretch")
    right.download_button(
        f"Download all {len(stuck)} stuck cases",
        stuck.to_csv(index=False),
        file_name=f"stuck-{week}.csv",
        width="stretch",
    )
    st.download_button(
        "Download five weeks of KPIs",
        snapshots.to_csv(index=False),
        file_name=f"kpis-{week}.csv",
        mime="text/csv",
    )
    st.caption("In the CSV, on_time and returned are fractions. Format them as percentages.")
    with st.container(border=True, key="card-brief"):
        st.markdown(text)


def cost_page(steps) -> None:
    st.warning(
        "The log holds no money. These numbers are only as good as the assumptions, so change them."
    )
    base = analysis.BASE
    left, right = st.columns([2, 3], gap="medium")
    with left, st.container(border=True, key="card-assumptions"):
        section("tune", "violet", "Assumptions", "Start with your own numbers, if you know them")
        costs = analysis.Costs(
            handling_minutes=st.slider(
                "Minutes of extra work for each handoff", 0, 60, int(base.handling_minutes)
            ),
            handling_rate=st.number_input(
                "Cost of an IT hour in €", 0.0, 500.0, base.handling_rate, help="Destatis, 2025"
            ),
            lost_share=st.slider(
                "Working time a requester loses while waiting, in %",
                0,
                50,
                int(base.lost_share * 100),
            )
            / 100,
            requester_rate=st.number_input(
                "Cost of a requester's hour in €",
                0.0,
                500.0,
                base.requester_rate,
                help="Destatis, 2025",
            ),
            longest_wait=st.slider(
                "Count a wait for this many working hours at most", 0, 100, int(base.longest_wait)
            ),
        )
    with right, st.container(border=True, key="card-cost"):
        result = analysis.cost(steps, costs)
        section("payments", "violet", "Assumed cost of all handoffs", "For the whole log")
        st.metric("Total", f"€{result['total']:,.0f}")
        st.altair_chart(charts.cost_bars(result), width="stretch")


def dashboard(steps) -> None:
    priorities = sorted(steps["priority"].unique())
    picked = st.pills("Priority", priorities, selection_mode="multi", default=priorities)
    steps = steps[steps["priority"].isin(picked)]
    if steps.empty:
        st.info("Pick at least one priority to see the charts.")
        return

    numbers = analysis.headline(steps)
    low, high = (analysis.cost(steps, c)["total"] for c in (analysis.LOW, analysis.HIGH))
    tiles = [
        ("Handoffs between teams", f"{numbers['handoffs']:,}", None),
        (
            f"Picked up in {analysis.TARGET_HOURS} hours",
            f"{numbers['on_time']:.0%}",
            "Working hours, Monday to Friday, 8:00 to 18:00.",
        ),
        ("Typical pickup", f"{numbers['median_hours']:.1f} h", "Median, in working hours."),
        ("Came back again", f"{numbers['returned']:.0%}", "To a team that had the case before."),
        ("Stuck for 2 days", f"{numbers['stuck']:,}", "Two working days without any update."),
        (
            "Assumed cost",
            f"€{low / 1000:,.0f}k to {high / 1000:,.0f}k",
            "Not measured. The log holds no money, see the assumptions.",
        ),
    ]
    for i, (column, (label, value, note)) in enumerate(
        zip(st.columns([2, 2, 2, 2, 2, 3]), tiles, strict=True)
    ):
        with column, st.container(key=f"tile{i}"):
            st.metric(label, value, help=note)

    left, right = st.columns([3, 2], gap="medium")
    with left, st.container(border=True, key="card-waits"):
        section(
            "hourglass_bottom",
            "orange",
            "A few forgotten cases hold most of the waiting",
            "Working hours from a handoff to the next update",
        )
        waits = analysis.by_wait(steps)
        st.altair_chart(charts.wait_bars(waits), width="stretch")
        table(waits)

    with right, st.container(border=True, key="card-weeks"):
        section(
            "calendar_month",
            "green",
            "On time, week by week",
            f"Within {analysis.TARGET_HOURS} working hours. The dashed line is the average",
        )
        weeks = analysis.by_week(steps)
        st.altair_chart(charts.week_line(weeks, numbers["on_time"]), width="stretch")
        table(weeks)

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


LOG = os.environ.get("HANDOFFLENS_LOG", analysis.DATA)  # your own event log, if you have one
steps = all_steps(LOG)

st.title("Where work waits between teams")
tab_page, tab_brief, tab_cost = st.tabs(["Dashboard", "Weekly brief", "What does it cost?"])
with tab_page:
    dashboard(steps)
with tab_brief:
    weekly_brief(LOG)
with tab_cost:
    cost_page(steps)
