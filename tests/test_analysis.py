"""Small invented logs with answers worked out by hand."""

import pandas as pd
import pytest

from handofflens import analysis


def make_log(*rows):
    """Each row: case, time, team, state. 7 March 2016 is a Monday."""
    log = pd.DataFrame(rows, columns=["case", "time", "team", "state"])
    return log.assign(
        time=pd.to_datetime("2016-03-" + log["time"]), type="Printer", priority="3 - Moderate"
    )


def hours(start, end):
    times = pd.to_datetime(pd.Series([start, end]))
    return analysis.working_hours(times[:1], times[1:].set_axis([0])).iloc[0]


@pytest.mark.parametrize(
    ("start", "end", "expected"),
    [
        ("2016-03-07 09:00", "2016-03-07 11:30", 2.5),  # same morning
        ("2016-03-07 17:00", "2016-03-08 09:00", 2),  # over one night
        ("2016-03-11 17:00", "2016-03-14 09:00", 2),  # over a weekend
        ("2016-03-12 10:00", "2016-03-13 15:00", 0),  # inside a weekend
        ("2016-03-07 05:00", "2016-03-07 23:00", 10),  # one full day
        ("2016-03-07 08:00", "2016-03-14 08:00", 50),  # one full week
    ],
)
def test_working_hours(start, end, expected):
    assert hours(start, end) == pytest.approx(expected)
