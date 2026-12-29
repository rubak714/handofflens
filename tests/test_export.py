from handofflens import analysis, brief


def test_export_matches_week_end_counts():
    log = analysis.load()
    rows = brief.weekly_kpis(log, "2016-W19")
    assert rows["week"].tolist() == [f"2016-W{i}" for i in range(15, 20)]
    assert rows.iloc[-1].drop("week").to_dict() == brief.week_numbers(log, "2016-W19")
    assert rows["on_time"].between(0, 1).all()
