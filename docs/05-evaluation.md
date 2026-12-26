# 🧪 Evaluation

Every recommendation in this project was put on trial first. Some did not survive.
The tables are written by scripts: `python -m experiments.run`

**The sample:** 24,644 real incidents with 18,856 handoffs, opened between 29 February and 31 May 2016.
Where a rule is learned, it is learned from earlier cases and tested on later ones.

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

**The answer: not worth it.** The rule repairs fewer than 5 of 100 cases that changed teams, and about one
in four of its changes takes a case away from the team that solved it. I do not recommend it.

## 🧗 Are handoffs slow, or are hard cases handed over?

**The doubt.** A broken server is passed around more often than a forgotten password. So handoffs may
look slow only because the cases are harder.

**The test.** Compare only cases of the same type and priority, in groups with at least ten cases on
both sides.

<!-- hard-cases:start -->
| Typical open time | No handoff | With a handoff |
|---|---:|---:|
| All cases | 0.6 hours | 3.3 days |
| Same type and same priority | 17.9 hours | 4.5 days |

Slower with a handoff in 87 of 98 comparable groups.
<!-- hard-cases:end -->

**The answer: the gap stays.** Types that get handed over do take longer even without a handoff, so hard
cases play a part. But inside the same type and priority, the gap is still there. This is no proof of a
cause, because two cases of the same type can differ in ways the log does not show. That is why the
recommendation is a pilot and not a roll-out.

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
waiting still lies ahead. Reminding after 10 hours would send two thirds more messages, and my guess is
that messages which come too often get ignored.

## 🎰 Could a useless pilot look like a success?

**The doubt.** Pilots usually start with the slowest teams. What happens to such teams if nobody does
anything?

**The test.** Choose the five slowest teams from the first seven weeks, then look at the next six.
This project changed nothing at this company, and the log mentions no pilot.

<!-- slow-teams:start -->
| Picked up on time | Weeks 1 to 7 | Weeks 8 to 13 |
|---|---:|---:|
| Group 72 | 18% | 69% |
| Group 9 | 25% | 15% |
| Group 10 | 27% | 65% |
| Group 76 | 30% | 49% |
| Group 25 | 36% | 48% |
| **These five** | **30%** | **55%** |
| **The other teams** | **66%** | **66%** |
<!-- slow-teams:end -->

**The answer: yes, easily.** The five slowest teams went from 30% to 55% without any pilot. Whoever
had started one in week 8 would have celebrated. A team is often chosen in its worst weeks, and
afterwards it returns to normal. So every pilot needs a comparison group.

## 🎲 How much better must a pilot be, to be more than luck?

**The test.** Take the ten slowest teams, split them into two groups of five in every possible way, and
compare how both groups changed. Neither was touched, so every difference is luck.

<!-- luck:start -->
|  | Result |
|---|---:|
| Possible splits of the ten slowest teams | 252 |
| Typical difference between two untouched groups | 9 points |
| Difference that luck reaches in 1 of 20 splits | 24 points |
<!-- luck:end -->

**The answer: more than 24 points.** That is a lot, because only a few teams take part and they differ so
much. A pilot that improves by 10 points may be good, but it cannot prove it. More teams or a longer
pilot would make the test sharper.
