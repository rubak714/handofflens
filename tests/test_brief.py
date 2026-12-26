import pandas as pd
import pytest

from handofflens import brief
from tests.test_analysis import make_log

LOG = make_log(
    ("A", "07 09:00", "Desk", "open"),
    ("A", "07 10:00", "Network", "open"),  # picked up after 2 hours
    ("A", "07 12:00", "Desk", "open"),  # returned, picked up on Thursday
    ("A", "10 12:00", "Desk", "done"),
    ("B", "08 09:00", "Desk", "open"),
    ("B", "08 10:00", "Server", "open"),  # nobody looks at it for two weeks
    ("B", "22 10:00", "Server", "done"),
    ("C", "11 17:00", "Desk", "open"),
    ("C", "11 17:30", "Network", "open"),  # Friday evening, not decided yet
    ("C", "14 09:00", "Network", "done"),
)


def test_a_week_starts_on_monday():
    start, end = brief.week_bounds("2016-W10")
    assert start == pd.Timestamp("2016-03-07")
    assert end == pd.Timestamp("2016-03-14")
    assert brief.week_name(start) == "2016-W10"


def test_the_numbers_of_a_week_by_hand():
    numbers = brief.week_numbers(LOG, "2016-W10")
    assert numbers["new"] == 3
    assert numbers["handoffs"] == 4
    assert numbers["on_time"] == pytest.approx(1 / 3)  # A yes, A no, B no, C not decided
    assert numbers["returned"] == 0.25
    assert numbers["stuck"] == 1


def test_later_events_do_not_change_an_old_week():
    end = brief.week_bounds("2016-W10")[1]
    known_then = LOG[LOG["time"] < end]
    assert brief.week_numbers(LOG, "2016-W10") == brief.week_numbers(known_then, "2016-W10")


@pytest.mark.parametrize(
    ("value", "more_is_better", "expected"),
    [
        (0.60, True, "➖ normal"),
        (0.70, True, "✅ better"),
        (0.50, True, "⚠️ worse"),
        (0.70, False, "⚠️ worse"),
        (0.50, False, "✅ better"),
    ],
)
def test_a_small_move_is_not_news(value, more_is_better, expected):
    assert brief.verdict(value, [0.58, 0.62, 0.65, 0.61], more_is_better) == expected


def test_the_stuck_list_names_who_has_the_case():
    stuck = brief.stuck_cases(LOG, "2016-W10")
    assert stuck["case"].tolist() == ["B"]
    assert stuck.loc[0, "team"] == "Server"
    assert stuck.loc[0, "work_hours"] == 38  # Tuesday 10:00 to the end of Friday


def test_decisions_name_a_team_an_owner_and_a_number():
    first = brief.decisions(LOG, "2016-W10")[0]
    assert first == {
        "ask": "Clear the stuck list, starting with Server (1)",
        "owner": "The leads of these teams",
        "metric": "Stuck handoffs, now 1",
    }


def test_a_small_team_is_not_put_on_the_spot():
    # Network and Server have fewer than 40 handoffs, too few to judge them.
    assert len(brief.decisions(LOG, "2016-W10")) == 1


def test_a_brief_needs_four_weeks_to_compare_with():
    with pytest.raises(ValueError, match="fewer than four"):
        brief.write_brief(LOG, "2016-W10")


def test_a_brief_needs_events():
    with pytest.raises(ValueError, match="no events"):
        brief.write_brief(LOG, "2016-W30")


def test_the_verdict_fits_the_rounded_numbers_in_the_table():
    # The table shows 24% and a range that starts at 24%. "Better" would confuse everybody.
    assert brief.verdict(0.2437, [0.2439, 0.29, 0.28, 0.27], False) == "➖ normal"
