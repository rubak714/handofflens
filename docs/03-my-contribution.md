# 🙋 My contribution and evidence

This page is for what I have done myself. Everything here is **open** until I have really done it.
Claude wrote the questions and the exercise, not the answers.

## ✍️ My small core function (open)

**The task.** Today every handoff counts as stuck after 20 working hours, no matter how urgent it is. I want
to decide that myself, in one small function in `handofflens/my_core_logic.py`:

`needs_reminder(work_hours, priority)` returns `True` when the team should be reminded.

My own rule, written down before any code: _open_

| Hint | |
|---|---|
| The priorities in the log | `1 - Critical`, `2 - High`, `3 - Moderate`, `4 - Low` |
| Tools that are enough | `if`, `return`, or a small dictionary |
| Two tests in `tests/test_my_core_logic.py` | one critical and one low case with the same waiting time |
| A question to think about | what happens exactly at the limit? |
| A small change afterwards | what should happen with a priority nobody has heard of? |

## 🃏 Contribution card (open)

```text
Date and milestone:
The user problem I chose:
What I understood before implementation:
My decision and why (alternative considered):
Python function and tests I wrote myself:
AI tools used and what they assisted with:
Command I ran:
Expected and observed output:
What failed or surprised me:
What I changed and why:
Link to a real commit, CI run or screenshot:
What I can now explain without AI:
What I still need help learning:
```

## ▶️ My own runs (open)

| Date | What I ran | What I expected | What I saw |
|---|---|---|---|
| | `pytest` | | |
| | `python -m handofflens brief 2016-W19` | | |
| | `streamlit run app.py` | | |

## 🎤 Can I explain it without help? (open)

- [ ] what a handoff, a pickup and a stuck case are, and where they are defined
- [ ] why the brief may not look into the future
- [ ] why the slowest teams got better although nobody helped them
- [ ] why I do not recommend automatic routing
- [ ] which numbers are measured and which are assumed
- [ ] what I would ask the team leads before starting the pilot
