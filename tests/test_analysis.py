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


def test_a_change_of_team_is_a_handoff():
    steps = analysis.add_steps(
        make_log(
            ("A", "07 09:00", "Desk", "open"),
            ("A", "07 10:00", "Desk", "open"),
            ("A", "07 11:00", "Network", "open"),
            ("A", "07 14:00", "Network", "done"),
        )
    )
    assert steps["handoff"].tolist() == [False, False, True, False]
    assert steps.loc[2, "work_hours"] == 3


def test_the_first_event_of_the_next_case_is_no_handoff():
    steps = analysis.add_steps(
        make_log(("A", "07 09:00", "Desk", "done"), ("B", "07 09:30", "Network", "done"))
    )
    assert not steps["handoff"].any()


def test_a_missing_team_is_no_handoff():
    steps = analysis.add_steps(
        make_log(
            ("A", "07 09:00", "Desk", "open"),
            ("A", "07 10:00", None, "open"),
            ("A", "07 11:00", "Desk", "done"),
        )
    )
    assert not steps["handoff"].any()
    assert not steps["returned"].any()


def test_a_case_returns_when_the_team_had_it_before():
    steps = analysis.add_steps(
        make_log(
            ("A", "07 09:00", "Desk", "open"),
            ("A", "07 10:00", "Network", "open"),
            ("A", "07 11:00", "Server", "open"),
            ("A", "07 12:00", "Desk", "done"),
        )
    )
    assert steps["returned"].tolist() == [False, False, False, True]


def test_sent_back_marks_the_handoff_that_did_not_stick():
    steps = analysis.add_steps(
        make_log(
            ("A", "07 09:00", "Desk", "open"),
            ("A", "07 10:00", "Network", "open"),
            ("A", "07 11:00", "Network", "open"),
            ("A", "07 12:00", "Desk", "open"),
            ("A", "07 13:00", "Server", "done"),
        )
    )
    assert steps["sent_back"].tolist() == [False, True, False, False, False]


def test_waiting_for_the_requester_is_not_a_slow_pickup():
    steps = analysis.add_steps(
        make_log(
            ("A", "07 09:00", "Desk", "open"),
            ("A", "07 10:00", "Network", "waiting"),
            ("A", "09 10:00", "Network", "done"),
        )
    )
    assert steps["handoff"].sum() == 1
    assert steps["pickup"].sum() == 0
    parts = analysis.where_time_goes(steps)
    assert parts["Waiting for the requester or a supplier"] == 48
    assert parts["With a team, after the first look"] == 1


def test_events_after_the_date_are_ignored():
    log = make_log(
        ("A", "07 09:00", "Desk", "open"),
        ("A", "07 10:00", "Network", "open"),
        ("A", "11 10:00", "Desk", "done"),
    )
    steps = analysis.add_steps(log, as_of=pd.Timestamp("2016-03-08 10:00"))
    assert len(steps) == 2
    assert not steps.loc[1, "seen_again"]
    assert steps.loc[1, "work_hours"] == 10
    assert not steps.loc[1, "sent_back"]


def test_by_wait_shares_add_up():
    steps = analysis.add_steps(
        make_log(
            ("A", "07 09:00", "Desk", "open"),
            ("A", "07 09:30", "Network", "open"),
            ("A", "07 10:00", "Desk", "open"),
            ("A", "10 09:30", "Desk", "done"),
        )
    )
    table = analysis.by_wait(steps).set_index("wait")
    assert table.loc["up to 1 hour", "share_of_handoffs"] == 0.5
    assert table.loc["2 to 5 days", "share_of_waiting"] == pytest.approx(29.5 / 30)


def test_pickups_per_team():
    steps = analysis.add_steps(
        make_log(
            ("A", "07 09:00", "Desk", "open"),
            ("A", "07 10:00", "Network", "open"),
            ("A", "07 12:00", "Network", "done"),
            ("B", "07 09:00", "Desk", "open"),
            ("B", "07 10:00", "Network", "open"),
            ("B", "10 10:00", "Desk", "done"),
        )
    )
    network = analysis.pickups(steps, ["team"]).set_index("team").loc["Network"]
    assert network["handoffs"] == 2
    assert network["on_time"] == 0.5
    assert network["work_hours"] == 32
    assert network["hours_over_target"] == 26
    assert network["stuck"] == 1
    assert network["sent_back"] == 0.5


def test_cost_by_hand():
    steps = analysis.add_steps(
        make_log(
            ("A", "07 09:00", "Desk", "open"),
            ("A", "07 10:00", "Network", "open"),
            ("A", "07 14:00", "Network", "done"),
            ("B", "07 09:00", "Desk", "open"),
            ("B", "07 10:00", "Network", "open"),
            ("B", "18 10:00", "Network", "done"),
        )
    )
    costs = analysis.Costs(
        handling_minutes=30, handling_rate=60, lost_share=0.1, requester_rate=40, longest_wait=20
    )
    result = analysis.cost(steps, costs)
    assert result["handling"] == 60  # two handoffs, half an hour each
    assert result["waiting"] == pytest.approx(96)  # 4 + 20 hours, not 4 + 90
    assert result["total"] == pytest.approx(156)


def test_a_log_without_a_team_column_is_refused(tmp_path):
    path = tmp_path / "log.csv"
    path.write_text("case,time,state,type,priority\nA,2016-03-07 09:00,open,x,1\n")
    with pytest.raises(ValueError, match="team"):
        analysis.load(path)


def test_an_unknown_state_is_refused(tmp_path):
    path = tmp_path / "log.csv"
    path.write_text("case,time,team,state,type,priority\nA,2016-03-07 09:00,Desk,asleep,x,1\n")
    with pytest.raises(ValueError, match="asleep"):
        analysis.load(path)


def many(prefix, count, first, last, day="07", kind="Printer"):
    """The same short case several times: opened by one team, finished by another."""
    rows = []
    for i in range(count):
        rows.append((f"{prefix}{i}", f"{day} 09:00", first, "open"))
        rows.append((f"{prefix}{i}", f"{day} 10:00", last, "done"))
    return make_log(*rows).assign(type=kind)


def test_routing_test_learns_from_the_past_only():
    log = pd.concat(
        [
            many("past", 20, "Desk", "Network"),
            many("fixed", 3, "Desk", "Network", day="21"),
            many("broken", 2, "Desk", "Desk", day="22"),
            many("new", 4, "Desk", "Server", day="23", kind="Never seen before"),
        ]
    )
    cases = analysis.case_table(analysis.add_steps(log))
    result = analysis.routing_test(cases, split="2016-03-14")
    assert result == {
        "later_cases": 9,
        "later_moved": 7,
        "rules": 1,
        "rerouted": 5,
        "fixed": 3,
        "broken": 2,
    }


def test_like_for_like_compares_inside_one_type():
    slow = many("moved", 10, "Desk", "Network", kind="Server room")
    slow.loc[slow["state"] == "done", "time"] += pd.Timedelta(hours=5)
    log = pd.concat(
        [
            slow,
            many("kept", 10, "Desk", "Desk", kind="Server room"),
            many("easy", 30, "Desk", "Desk"),
        ]
    )
    result = analysis.like_for_like(analysis.case_table(analysis.add_steps(log)))
    assert result["groups"] == 1  # the easy type never moved, so it proves nothing
    assert result["matched_without"] == 1
    assert result["matched_with"] == 6


def test_alerts_by_hand():
    steps = analysis.add_steps(
        make_log(
            ("A", "07 09:00", "Desk", "open"),
            ("A", "07 10:00", "Network", "open"),
            ("A", "07 14:00", "Network", "done"),
            ("B", "07 09:00", "Desk", "open"),
            ("B", "07 10:00", "Network", "open"),
            ("B", "11 10:00", "Network", "done"),
        )
    )
    alert = analysis.alert_test(steps, weeks=1, limits=(20,)).iloc[0]
    assert alert["alerts"] == 1
    assert alert["waiting_after_alert"] == pytest.approx(20 / 44)


def test_route_grid_counts_every_direction_alone():
    steps = analysis.add_steps(
        make_log(
            ("A", "07 09:00", "Desk", "open"),
            ("A", "07 10:00", "Network", "open"),
            ("A", "07 11:00", "Desk", "done"),
            ("B", "07 09:00", "Desk", "open"),
            ("B", "07 10:00", "Network", "done"),
        )
    )
    grid = analysis.route_grid(steps).set_index(["from_team", "team"])
    assert grid.loc[("Desk", "Network"), "handoffs"] == 2
    assert grid.loc[("Desk", "Network"), "sent_back"] == 0.5
    assert grid.loc[("Network", "Desk"), "sent_back"] == 0


def test_the_empty_end_of_the_log_is_no_normal_week():
    weeks = analysis.by_week(analysis.add_steps(analysis.load()))
    assert len(weeks) == 13
    assert weeks["week"].max() == pd.Timestamp("2016-05-23")
