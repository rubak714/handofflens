# HandoffLens

**Where does work wait between teams?** HandoffLens reads the log of a ticket system, finds the cases that
got stuck between two teams, and writes a one-page brief for a COO: what to decide, who owns it, and how
we will know that it worked.

[![CI](https://github.com/rubak714/handofflens/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/handofflens/actions/workflows/ci.yml)
![Python 3.13](docs/badges/python.svg)
![pandas](docs/badges/pandas.svg)
![Streamlit](docs/badges/streamlit.svg)
![Real anonymous data](docs/badges/data.svg)
![Costs are assumptions](docs/badges/costs.svg)
[![License: MIT](docs/badges/license.svg)](LICENSE)

> [!IMPORTANT]
> **The incidents are real, the project is not.** The log comes from an unnamed IT company and is public. I
> never worked there, nothing was changed there, and no money was saved. Every euro is an assumption. An AI
> assistant wrote most of this, and I say [exactly which parts](docs/AI_ASSISTANCE.md).

![Dashboard with handoffs, waiting times, slow teams and routes that send work back](docs/screenshots/dashboard.png)

⏱️ **In a hurry?** Read one [weekly brief](docs/briefs/2016-W19.md) and the
[case study with the pilot](docs/01-problem-and-pilot.md).

| 🔎 Understand | 📋 Decide | ✅ Check |
|---|---|---|
| [The problem](#-the-problem) | [Results](#-results) | [Evaluation](docs/05-evaluation.md) |
| [How it works](#-how-it-works) | [Recommendations](#-what-i-recommend) | [Tests](#-tests) |
| [The data](docs/DATA.md) | [The weekly brief](#-the-weekly-brief) | [Limits](#-limits) |
| [Decisions](docs/02-decisions.md) | [Messages to three readers](docs/stakeholder-messages.md) | [Ownership and evidence](#-ownership-and-evidence) |

## 🧭 The problem

Every team looks fine on its own, and still some cases take weeks. The waiting often happens **between** the
teams: one has passed the case on, the other has not looked yet, and nobody feels responsible.

I am interested in this because it is a question about people and processes, not only about software. Who
owns a case in the moment it changes hands?

## 📊 Results

<!-- results:start -->
<table>
<tr>
<th width="210" align="left">What I measured</th>
<th width="400" align="left">What it means</th>
<th width="220" align="left">Result</th>
</tr>
<tr>
<td>🤝 Handoffs</td>
<td>How often a case moved to another team, in 24,644 cases</td>
<td><b>18,856</b></td>
</tr>
<tr>
<td>⚡ Fast pickups</td>
<td>Somebody looked at the case within 4 working hours</td>
<td><b>62%</b> of handoffs</td>
</tr>
<tr>
<td>🧊 Forgotten cases</td>
<td>Nobody looked at the case for more than a working week</td>
<td><b>5%</b> of handoffs</td>
</tr>
<tr>
<td>⏳ Their waiting time</td>
<td>How much of all the waiting comes from these forgotten cases</td>
<td><b>65%</b> of all waiting</td>
</tr>
<tr>
<td>↩️ Sent back</td>
<td>The next team gave the case straight back</td>
<td><b>19%</b> of handoffs</td>
</tr>
</table>
<!-- results:end -->

`python -m experiments.run` writes these numbers, nobody types them.

## 💡 What I recommend

| | Recommendation | Owner | Measured by |
|---|---|---|---|
| ⏰ | Remind a team after 20 working hours without an update | Head of IT service | cases stuck at the end of the week |
| 👤 | One named person looks at each incoming queue | Lead of each team | handoffs picked up within 4 working hours |
| 📝 | A short list of what a handoff must contain, for the routes that bounce most | Leads of both teams | handoffs sent straight back |
| ❌ | **Not** automatic routing | | it would repair fewer than 5 of 100 moved cases |

**The most useful finding was a warning.** The five slowest teams improved from 30% to 55% on time, although
this project changed nothing. A pilot without a comparison group would have looked like a success. So the
[pilot plan](docs/01-problem-and-pilot.md#the-pilot) has one, and it says in advance when to stop.

## 🧩 How it works

![Block diagram: event log, handoffs, experiments and decisions, the life of one case, and the way from a finding to a result](docs/diagrams/how-it-works.svg)

| Part | Job |
|---|---|
| [`analysis.py`](handofflens/analysis.py) | every definition: handoff, pickup, stuck, sent back, cost |
| [`brief.py`](handofflens/brief.py) | the page for one week, with only what was known that week |
| [`app.py`](app.py) | the dashboard |
| [`experiments/`](experiments/run.py) | puts every recommendation on trial |

## 🚀 Start it

Tested with Python 3.13. The data is in the repository, so there is nothing to download.

```bash
git clone https://github.com/rubak714/handofflens.git
cd handofflens
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

It also reads [your own log](docs/DATA.md#your-own-log), if it has a case, a time, a team and a state.

## 📋 The weekly brief

```bash
python -m handofflens brief 2016-W19
```

![Weekly brief with five numbers and three decisions, each with an owner](docs/screenshots/brief.png)

A number is called better or worse only when it leaves the range of the last four weeks. No language model
writes this page, so every sentence can be traced back to the log.

## 💶 What does it cost?

![Cost page with five assumptions that can be changed](docs/screenshots/cost.png)

The log holds no money, so the page shows its assumptions and lets the reader change them. The hourly rates
come from the [Federal Statistical Office of Germany](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/04/PD26_148_624.html), the rest are guesses.

## 🏭 What it has to do with real work

| In this project | In a company |
|---|---|
| Handoffs between support teams | sales to customer success, product to engineering |
| One page with a decision, an owner and a number | a weekly meeting with the management |
| A comparison group and a stop rule | knowing whether a change really worked |
| [One finding, three messages](docs/stakeholder-messages.md) | bringing teams along, not only convincing the boss |

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
pytest
```

| Level | What it checks |
|---|---|
| Analysis | small invented logs with answers worked out by hand |
| Brief | an old week never changes when later events arrive |
| Page | the dashboard opens, and filters and assumptions change the numbers |
| Documents | every table matches the data, and every link works |

GitHub runs them on Linux and Windows on every push. Six defects that the tests did **not** find are in the
[debug log](docs/04-debug-log.md).

## 🚧 Limits

A wait ends with the next update, so a team that works without writing anything down looks slow. The log is
from 2016, covers IT support only, and cannot prove a cause. The tool judges queues, never people. The
[full list](docs/LIMITATIONS.md) says more.

## 🙋 Ownership and evidence

I am Rubaiya. I have a Master's degree in IT and I live in Germany. I chose the goal of this project and the
rules for honesty and style. Claude, an AI assistant, designed and wrote the code, the tests, the experiments
and the first version of the documents.

| | Status |
|---|---|
| 🎯 [Problem and pilot](docs/01-problem-and-pilot.md) | draft by Claude, my own words are open |
| 🧠 [Decisions](docs/02-decisions.md) | proposed by Claude, my review is open |
| ✍️ [My own function and tests](docs/03-my-contribution.md) | open |
| 🐞 [Debug log](docs/04-debug-log.md) | defects found by Claude, my own entries are open |
| 📏 [Evaluation](docs/05-evaluation.md) | five experiments, run by Claude |
| 🤖 [AI assistance](docs/AI_ASSISTANCE.md) | who did what, part by part |

"Open" changes only when I have really done it.

<details>
<summary>📖 Sources</summary>

- Data: Amaral, Fantinato and Peres (2018),
  [Incident management process enriched event log](https://doi.org/10.24432/C57S4H), CC BY 4.0
- Hourly labour costs 2025: [Destatis](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/04/PD26_148_624.html)
- Coding guidelines: [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)

</details>

[MIT License](LICENSE)
