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


EXPERIMENTS = {"routing": routing}


def main() -> None:
    steps = analysis.add_steps(analysis.load())
    for name, experiment in EXPERIMENTS.items():
        write_block(PAGE, name, experiment(steps))


if __name__ == "__main__":
    main()
