"""Runs all experiments on the log and writes the tables into the documents.

python -m experiments.run
"""

from pathlib import Path

from experiments.report import table, write_block
from handofflens import analysis

PAGE = Path("docs/experiments.md")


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
    days = "{:.1f} days".format
    rows = [
        ["All cases", days(r["raw_without"] / 24), days(r["raw_with"] / 24)],
        [
            "Same type and same priority",
            days(r["matched_without"] / 24),
            days(r["matched_with"] / 24),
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


EXPERIMENTS = {"routing": routing, "hard-cases": hard_cases, "reminders": reminders}


def main() -> None:
    steps = analysis.add_steps(analysis.load())
    for name, experiment in EXPERIMENTS.items():
        write_block(PAGE, name, experiment(steps))


if __name__ == "__main__":
    main()
