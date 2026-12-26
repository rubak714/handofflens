# 📦 The data

**Source:** Amaral, C., Fantinato, M., and Peres, S. (2018).
[Incident management process enriched event log](https://doi.org/10.24432/C57S4H), UCI Machine Learning
Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It comes from the ticket system of an
IT company. Its authors made people, teams and places anonymous.

**What was changed:** six of 36 columns are kept, eight states became three, and 274 cases opened after
May 2016 were left out. `python -m handofflens.prepare incident_event_log.csv` does this again.

| Column | Meaning |
|---|---|
| `case` | number of the incident |
| `time` | when this update was made |
| `team` | who has the case. Empty means nobody wrote it down |
| `state` | `open`, `waiting` (for the requester or a supplier) or `done` |
| `type` | kind of problem, as first recorded |
| `priority` | as first recorded |

## Your own log

Any CSV file with these six columns works, one row for each update:

```bash
python -m handofflens brief 2026-W40 --log my-log.csv
```

For the dashboard, set the variable `HANDOFFLENS_LOG` to the path of the file. Nothing is sent anywhere.
