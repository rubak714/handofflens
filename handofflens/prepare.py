"""Turn the UCI incident log into the small, standard event log HandoffLens reads.

Run once: python -m handofflens.prepare path/to/incident_event_log.csv
"""

import sys
from pathlib import Path

import pandas as pd

OUT = Path(__file__).parent.parent / "data" / "events.csv.gz"

# The log was extracted so that only a handful of incidents opened after May 2016 are in it.
OPENED_BEFORE = "2016-06-01"


def simple_state(state: str) -> str:
    if state in ("Resolved", "Closed"):
        return "done"
    return "waiting" if state.startswith("Awaiting") else "open"


def prepare(raw: pd.DataFrame) -> pd.DataFrame:
    opened = pd.to_datetime(raw["opened_at"], format="%d/%m/%Y %H:%M")
    raw = raw[opened < OPENED_BEFORE]
    cases = raw.groupby("number")
    # Type and priority as first recorded, because later edits would leak the answer
    # into the routing test.
    first_type = (
        cases["subcategory"].transform("first") + " / " + cases["u_symptom"].transform("first")
    )
    log = pd.DataFrame(
        {
            "case": raw["number"],
            "time": pd.to_datetime(raw["sys_updated_at"], format="%d/%m/%Y %H:%M"),
            "team": raw["assignment_group"].replace("?", None),
            "state": raw["incident_state"].map(simple_state),
            "type": first_type,
            "priority": cases["priority"].transform("first"),
        }
    )
    return log


if __name__ == "__main__":
    log = prepare(pd.read_csv(sys.argv[1], dtype=str, keep_default_na=False))
    OUT.parent.mkdir(exist_ok=True)
    log.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"{log['case'].nunique():,} incidents, {len(log):,} events written to {OUT}")
