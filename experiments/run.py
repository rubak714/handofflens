"""Runs all experiments on the log and writes the tables into the documents.

python -m experiments.run
"""

from itertools import combinations
from pathlib import Path

import pandas as pd

from experiments.report import table, wide_table, write_block
from handofflens import analysis

README = Path("README.md")
PAGE = Path("docs/05-evaluation.md")


def routing(steps) -> str:
    cases = analysis.case_table(steps)
    rows = []
    for share in (0.6, 0.7, 0.8):
        r = analysis.routing_test(cases, split="2016-05-01", min_share=share)
        rows.append([f"{share:.0%}", *(f"{r[k]:,}" for k in ("later_moved", "fixed", "broken"))])
    header = [
        "Rule: the usual team finishes at least",
        "Cases that changed teams in May",
        "Fixed by the rule",
        "Made worse",
    ]
    return table(header, rows)


def hard_cases(steps) -> str:
    r = analysis.like_for_like(analysis.case_table(steps))

    def days(hours: float) -> str:
        return f"{hours / 24:.1f} days" if hours >= 24 else f"{hours:.1f} hours"

    rows = [
        ["All cases", days(r["raw_without"]), days(r["raw_with"])],
        [
            "Same type and same priority",
            days(r["matched_without"]),
            days(r["matched_with"]),
        ],
    ]
    note = f"\n\nSlower with a handoff in {r['groups_slower']} of {r['groups']} comparable groups."
    return table(["Typical open time", "No handoff", "With a handoff"], rows) + note


def reminders(steps) -> str:
    in_range = steps[steps["time"] < "2016-05-30"]
    result = analysis.alert_test(in_range, weeks=13)
    rows = [
        [f"{r.limit:.0f} hours", f"{r.alerts_per_week:.0f}", f"{r.waiting_after_alert:.0%}"]
        for r in result.itertuples()
    ]
    return table(["Remind after", "Reminders per week", "Waiting that comes later"], rows)


def slow_teams(steps) -> str:
    """Pick the slowest teams as a pilot would, then look at them later. Nothing was changed."""
    before = analysis.pickups(steps[steps["time"] < "2016-04-18"], ["team"]).set_index("team")
    later = steps[steps["time"].between("2016-04-18", "2016-05-30", inclusive="left")]
    after = analysis.pickups(later, ["team"]).set_index("team")
    known = before[(before["handoffs"] >= 100) & (after["handoffs"].reindex(before.index) >= 50)]
    slowest = known.nsmallest(5, "on_time")
    rows = [
        [team, f"{row['on_time']:.0%}", f"{after.loc[team, 'on_time']:.0%}"]
        for team, row in slowest.iterrows()
    ]
    others = known.index.difference(slowest.index)
    for name, teams in (("**These five**", slowest.index), ("**The other teams**", others)):
        shares = [
            (t.loc[teams, "on_time"] * t.loc[teams, "handoffs"]).sum()
            / t.loc[teams, "handoffs"].sum()
            for t in (before, after)
        ]
        rows.append([name, *(f"**{share:.0%}**" for share in shares)])
    return table(["Picked up on time", "Weeks 1 to 7", "Weeks 8 to 13"], rows)


def luck(steps) -> str:
    """Split the ten slowest teams in every possible way, and compare two groups nobody touched."""
    before = steps[steps["pickup"] & (steps["time"] < "2016-04-18")]
    after = steps[steps["pickup"] & steps["time"].between("2016-04-18", "2016-05-29 23:59")]
    tables = []
    for part in (before, after):
        on_time = part["work_hours"] <= analysis.TARGET_HOURS
        tables.append(on_time.groupby(part["team"]).agg(["sum", "size"]))
    first, second = tables
    known = first[(first["size"] >= 100) & (second["size"].reindex(first.index) >= 50)]
    ten = (known["sum"] / known["size"]).nsmallest(10).index

    def change(teams) -> float:
        rates = [t.loc[teams, "sum"].sum() / t.loc[teams, "size"].sum() for t in tables]
        return rates[1] - rates[0]

    gaps = []
    for pilot in combinations(ten, 5):
        gaps.append(abs(change(list(pilot)) - change(list(ten.difference(pilot)))) * 100)
    typical, large = pd.Series(gaps).quantile([0.5, 0.95])
    rows = [
        ["Possible splits of the ten slowest teams", f"{len(gaps)}"],
        ["Typical difference between two untouched groups", f"{typical:.0f} points"],
        ["Difference that luck reaches in 1 of 20 splits", f"{large:.0f} points"],
    ]
    return table(["", "Result"], rows)


def results(steps) -> str:
    """The numbers in the README."""
    n = analysis.headline(steps)
    waits = analysis.by_wait(steps).set_index("wait").loc["over 1 week"]
    sent_back = steps["sent_back"].sum()
    rows = [
        [
            "🤝 Handoffs",
            f"How often a case moved to another team, in {steps['case'].nunique():,} cases",
            f"<b>{n['handoffs']:,}</b>",
        ],
        [
            "⚡ Fast pickups",
            f"Somebody looked at the case within {analysis.TARGET_HOURS} working hours",
            f"<b>{n['on_time']:.0%}</b> of handoffs",
        ],
        [
            "🧊 Forgotten cases",
            "Nobody looked at the case for more than a working week",
            f"<b>{waits['share_of_handoffs']:.0%}</b> of handoffs",
        ],
        [
            "⏳ Their waiting time",
            "How much of all the waiting comes from these forgotten cases",
            f"<b>{waits['share_of_waiting']:.0%}</b> of all waiting",
        ],
        [
            "↩️ Sent back",
            "The next team gave the case straight back",
            f"<b>{sent_back / n['handoffs']:.0%}</b> of handoffs",
        ],
    ]
    return wide_table(["What I measured", "What it means", "Result"], rows)


EXPERIMENTS = {
    "routing": routing,
    "hard-cases": hard_cases,
    "reminders": reminders,
    "slow-teams": slow_teams,
    "luck": luck,
}


def main() -> None:
    steps = analysis.add_steps(analysis.load())
    for name, experiment in EXPERIMENTS.items():
        write_block(PAGE, name, experiment(steps))
    write_block(README, "results", results(steps))


if __name__ == "__main__":
    main()
