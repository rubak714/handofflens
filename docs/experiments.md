# 🧪 Experiments

Every recommendation in this project was put on trial first. Some did not survive.
The tables are written by scripts: `python -m experiments.run`

## 🤖 Would automatic routing help?

**The idea.** Look at which team usually finishes a type of case, and send new cases of that type there
directly. It sounds like the obvious fix.

**The test.** Learn the usual team from cases opened before May, then try the rule on the cases from May.

<!-- routing:start -->
| Rule: the usual team finishes at least | Cases that changed teams in May | Fixed by the rule | Made worse |
|---|---:|---:|---:|
| 60% | 2,484 | 121 | 49 |
| 70% | 2,484 | 117 | 45 |
| 80% | 2,484 | 1 | 0 |
<!-- routing:end -->

**The answer: not worth it.** Most types either already start with the right team, or have no usual
team at all. The rule would touch a few dozen cases a week, and about one in four of its changes would
move a case away from the team that solved it. I do not recommend it.
