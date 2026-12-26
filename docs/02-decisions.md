# 🧠 Decisions

Claude made these proposals while building. I have not reviewed them yet, and a decision of my own is
still open in [my contribution](03-my-contribution.md).

## 1. Which data?

| | |
|---|---|
| **Options** | invented data · a public purchasing log (BPI Challenge 2019) · a public incident log (UCI) |
| **Choice** | the incident log |
| **Why** | it is real, and it records which team has a case at every moment. The purchasing log names people and steps, but no teams |
| **The price** | it is about IT support, from 2016, and the teams are only numbers |
| **What would change it** | a public log with handoffs between sales, product and customer success |

## 2. When is a handoff picked up?

| | |
|---|---|
| **Options** | the next update by anybody · the next update by another person · the first message to the requester |
| **Choice** | the next update by anybody |
| **Why** | it needs no names of employees, so nobody can use the tool to watch a single person |
| **The price** | sometimes the sender adds a note, and it counts as a pickup. Checked once with the original file: 60% instead of 62% would be on time |
| **What would change it** | teams that write many automatic updates |

## 3. Who writes the brief?

| | |
|---|---|
| **Options** | a language model · fixed sentences filled with numbers from the log |
| **Choice** | fixed sentences |
| **Why** | every number can be traced, the same week always gives the same brief, and no case data leaves the computer |
| **The price** | it reads a little dry, and it never finds a reason nobody has thought of |
| **What would change it** | free text in the log, for example the notes written at each handoff |

## 4. How to talk about money?

| | |
|---|---|
| **Options** | one number · a range · nothing |
| **Choice** | a range, and a page where every assumption can be changed |
| **Why** | a COO needs an idea of the size, but one exact number would look measured |
| **The price** | a wide range is less impressive |
| **What would change it** | real values for the time a handoff takes |
