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

## 🧗 Are handoffs slow, or are hard cases handed over?

**The doubt.** A broken server is passed around more often than a forgotten password. So handoffs may
look slow only because the cases are harder.

**The test.** Compare only cases of the same type and priority, in groups with at least ten cases on
both sides.

<!-- hard-cases:start -->
| Typical open time | No handoff | With a handoff |
|---|---:|---:|
| All cases | 0.0 days | 3.3 days |
| Same type and same priority | 0.7 days | 4.5 days |

Slower with a handoff in 87 of 98 comparable groups.
<!-- hard-cases:end -->

**The answer: both.** A part of the gap comes from harder cases, but most of it stays. It is still no
proof of a cause, because two cases of the same type can differ in ways the log does not show. That is
why the recommendation is a pilot and not a roll-out.

## ⏰ When should a reminder come?

**The idea.** Tell the team when nobody has touched a case for some time after a handoff.

**The test.** Count the reminders over 13 weeks, and the waiting that happened after each one. This is
the most a reminder could save, if everybody acted at once. In real life it will be less.

<!-- reminders:start -->
| Remind after | Reminders per week | Waiting that comes later |
|---|---:|---:|
| 10 hours | 243 | 73% |
| 20 hours | 148 | 62% |
| 30 hours | 106 | 55% |
| 50 hours | 63 | 45% |
<!-- reminders:end -->

**The answer: after 20 working hours.** That is about two reminders per team and week, and most of the
waiting still lies ahead. Reminding after 10 hours sends many more messages for little extra, and
messages that come too often are ignored.
