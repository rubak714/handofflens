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
