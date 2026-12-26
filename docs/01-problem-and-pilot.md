# 🧭 Problem and pilot

A short case study, from the problem to a decision. Claude wrote this draft from the results. My own
version of the problem, in my own words: _open, see [my contribution](03-my-contribution.md)_

## The situation

A company solves 1,900 IT incidents a week with 78 teams. Most are done within hours. But 38 of 100 cases
have to move to another team, and there the clock behaves differently: a case that never moves is typically
closed after 36 minutes, a case that moves is open for 3.3 days.

**The person with the problem** is a COO who hears "we are all busy" from every team, and still sees cases
that take weeks. Every team looks fine on its own. The waiting happens between them, where nobody looks.

## What the log shows

1. **It is not the average that hurts.** Most handoffs are picked up within 4 working hours. But 5 of 100
   lie untouched for more than a working week, and these hold 65% of all the waiting.
2. **One in five handoffs bounces.** It goes straight back to the sender. When Group 70 gives a case to
   Group 54, this happens in 54 of 100 cases.
3. **Harder cases are not the whole story.** Inside the same type and priority, cases with a handoff
   still take longer, in 87 of 98 groups.

## What I recommend

| | Recommendation | Owner | Measured by |
|---|---|---|---|
| 1 | Remind the team after 20 working hours without an update | Head of IT service | cases stuck at the end of the week |
| 2 | One named person per team looks at the incoming queue twice a day | Lead of each team | handoffs picked up within 4 working hours |
| 3 | Groups 70, 20 and 54 agree on a short list of what a handoff must contain | Leads of the three teams | handoffs sent straight back |

**What I do not recommend:** automatic routing. It sounds modern, but [the test](05-evaluation.md) showed
that it repairs fewer than 5 of 100 moved cases and makes others worse.

## The pilot

| | |
|---|---|
| **What** | recommendations 1 and 2 together |
| **Who** | the ten slowest teams. Five are drawn by lot and start, the other five go on as before |
| **How long** | six weeks |
| **Main number** | share of handoffs picked up within 4 working hours |
| **Must not get worse** | share sent straight back. Otherwise teams only push cases away faster |
| **Decided before the start** | what counts as a success, so that nobody can move the goal later |

The comparison group is the important part. In this log, the five slowest teams went from 30% to 55% on
time [without any pilot](05-evaluation.md). Without a comparison, that luck would look like our work.

| After six weeks, compared with the other five teams | Decision |
|---|---|
| more than 24 points better | roll it out, this is more than luck |
| better, but by less | promising, not proven. Go on with more teams |
| no better, or more cases sent back | stop, and ask the teams why |

## From plan to result

| Week | Step | Who |
|---|---|---|
| 0 | Show the numbers to the team leads first, and ask what the log does not know | operations |
| 0 | Agree on the main number, the limit and the end date | COO |
| 1 | Draw the teams, name the queue owners, switch on the reminder | team leads, IT |
| 1 to 6 | One-page [brief](briefs/2016-W19.md) every Monday | operations |
| 3 | Short check: is anybody drowning in reminders? | operations, team leads |
| 7 | Compare both groups and decide with the table above | COO |

## What it could be worth

The log holds no money. With assumed values, all handoffs of these three months cost between €173k and
€774k. I would not use this range to promise savings, for two reasons:

- It is the cost of **all** handoffs, and most of them are necessary.
- The model stops counting after two working days. So the long waits, the ones this pilot is about, hardly
  appear in it. The reason for the pilot is that nobody should be forgotten, not a sum in euros.

## The same method for other teams

The log only needs a case, a time, a team and a state. These examples are ideas, not tested:

| Handoff | A stuck case would be |
|---|---|
| Sales to customer success | a signed customer without a first meeting |
| Customer success to product | a feature request nobody has answered |
| Product to engineering | a specified ticket that nobody has started |
| Engineering to go-to-market | a finished feature nobody has announced |
