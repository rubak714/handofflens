# 🤝 HandoffLens

**HandoffLens finds work that got forgotten between two teams, and tells the boss what to do about it.**

[![CI](https://github.com/rubak714/handofflens/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/handofflens/actions/workflows/ci.yml)
![Python 3.13](docs/badges/python.svg)
![pandas](docs/badges/pandas.svg)
![Streamlit](docs/badges/streamlit.svg)
![Real anonymous data](docs/badges/data.svg)
![Costs are assumptions](docs/badges/costs.svg)
[![License: MIT](docs/badges/license.svg)](LICENSE)

![Dashboard with handoffs, waiting times, slow teams and routes that send work back](docs/screenshots/dashboard.png)

> [!IMPORTANT]
> **The data is real, but I never worked at this company.** The log is public and has no names. Nothing was
> changed there, and no money was saved. Claude, an AI assistant, wrote most of this project.
> [Who did what](#-who-did-what) is at the end.

⏱️ **Only two minutes?** Read one [weekly brief](docs/briefs/2016-W19.md). It fits on one page.

## 🌍 The real problem

You call the IT help desk. They pass your problem to another team. Then you hear nothing for a week.

Often nobody was lazy. The first team thinks: "I gave it away." The second team has not seen it yet. So for a
while, the problem belongs to nobody. This can happen in every company where work moves from one team to the
next.

These people feel it, and this is how the project can help them:

<table>
<tr>
<th width="180" align="left">Who</th>
<th width="330" align="left">Their problem</th>
<th width="330" align="left">What they get</th>
</tr>
<tr>
<td>🙋 The person waiting</td>
<td>Does not know who has the case, or if anybody is looking at it</td>
<td>A case that is not forgotten</td>
</tr>
<tr>
<td>👥 The team lead</td>
<td>Sees a long list, but not which cases are stuck</td>
<td>A list of stuck cases to download</td>
</tr>
<tr>
<td>🧑‍💼 The COO</td>
<td>Hears "we are busy" from every team, and still customers wait</td>
<td>One page with three decisions</td>
</tr>
</table>

**The business value:** a company does not have to make everybody faster. It can start with the few forgotten
cases, because most of the waiting is there. I do not promise a saving in euros, because the data cannot
prove one.

## 🧒 How I would explain it to a 10-year-old

Imagine you lost your jacket at school. You tell your teacher. Your teacher writes a note and puts it on the
desk of the caretaker.

But the caretaker does not see the note. Your teacher thinks: "The caretaker will find the jacket." The
caretaker thinks: "Nobody told me anything." And you are cold.

My program is like a friend who walks through the school every Monday and looks at all the desks. When a note
has been there for two days, the friend says: "Hey, please read this one!"

I looked at many thousands of such notes. Most of them were read quickly. But 5 of every 100 were left for
more than a week. So nobody has to run faster. We just must not forget those five.

## 🔎 What it does

HandoffLens reads a list of everything that happened to each case. Then it gives you three things:

<table>
<tr>
<th width="180" align="left">What you get</th>
<th width="330" align="left">What it shows</th>
<th width="330" align="left">Look at it</th>
</tr>
<tr>
<td>📊 A dashboard</td>
<td>Where cases wait, which teams are slow, and who sends work back</td>
<td><a href="docs/screenshots/dashboard.png">Picture</a></td>
</tr>
<tr>
<td>📋 A weekly brief</td>
<td>What happened this week, what to decide, and who should do it</td>
<td><a href="docs/briefs/2016-W19.md">Example</a></td>
</tr>
<tr>
<td>💶 A cost page</td>
<td>What the waiting could cost. You can change every number</td>
<td><a href="docs/screenshots/cost.png">Picture</a></td>
</tr>
</table>

This is the weekly brief. It says "better" or "worse" only when a number really leaves its normal range:

![Weekly brief with five numbers and three decisions, each with an owner](docs/screenshots/brief.png)

## 🧩 How it works

A **handoff** is the moment when a case moves to another team. The program measures how long it takes until
somebody looks at the case again. Nights and weekends do not count.

![Block diagram: event log, handoffs, experiments and decisions, the life of one case, and the way from a finding to a result](docs/diagrams/how-it-works.svg)

Each part has one job:

<table>
<tr>
<th width="180" align="left">Part</th>
<th width="330" align="left">Its job</th>
<th width="330" align="left">File</th>
</tr>
<tr>
<td>🔀 The finder</td>
<td>Finds every handoff and measures the wait after it</td>
<td><a href="handofflens/analysis.py">analysis.py</a></td>
</tr>
<tr>
<td>📋 The writer</td>
<td>Writes the page for one week, and never looks into the future</td>
<td><a href="handofflens/brief.py">brief.py</a></td>
</tr>
<tr>
<td>📊 The page</td>
<td>Shows the charts and lets you change the numbers</td>
<td><a href="app.py">app.py</a></td>
</tr>
<tr>
<td>🧪 The judge</td>
<td>Tests every idea before I recommend it</td>
<td><a href="experiments/run.py">run.py</a></td>
</tr>
</table>

## 📈 Results

The cases were opened at a real IT company within three months of 2016. A script writes these numbers, nobody
types them.

<!-- results:start -->
<table>
<tr>
<th width="180" align="left">What I measured</th>
<th width="330" align="left">What it means</th>
<th width="330" align="left">Result</th>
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

**What I would do with this:**

<table>
<tr>
<th width="180" align="left">Idea</th>
<th width="330" align="left">Why</th>
<th width="330" align="left">Would I do it?</th>
</tr>
<tr>
<td>⏰ Send a reminder after two working days</td>
<td>Most of the waiting comes after that point</td>
<td>✅ Yes, test it first</td>
</tr>
<tr>
<td>👤 Name one person for each inbox</td>
<td>Then a new case always belongs to somebody</td>
<td>✅ Yes, test it first</td>
</tr>
<tr>
<td>📝 Agree on what a handoff must contain</td>
<td>On one busy route, half of the cases come straight back</td>
<td>✅ Yes</td>
</tr>
<tr>
<td>🤖 Let the computer choose the team</td>
<td>It would fix fewer than 5 of 100 moved cases, and make some worse</td>
<td>❌ No</td>
</tr>
</table>

**The biggest surprise:** the five slowest teams got better all by themselves, from 30% to 55% on time. If I
had started helping them that week, I would have thought it was my work! So a fair test needs two groups: one
that gets help, and one that does not. My [plan for this test](docs/01-problem-and-pilot.md#the-pilot) also
says when to stop.

**What these results cannot say:**

- A team that works but writes nothing down looks slow.
- The data is from 2016 and only about IT support.
- The numbers show where cases wait, but not why.

More details: [all five tests](docs/05-evaluation.md) and the [full list of limits](docs/LIMITATIONS.md)

### 📥 The weekly numbers for Excel

Open **Weekly brief**, choose **2016-W19** and download the last five weeks as a CSV file. In Excel, format the columns
`on_time` and `returned` as percentages. These are the last two weeks:

<table>
<tr>
<th width="180" align="left">Week</th>
<th width="330" align="left">Handoffs, and picked up within 4 working hours</th>
<th width="330" align="left">Stuck cases at the end of the week</th>
</tr>
<tr>
<td>2016-W18</td>
<td>1,439, of them 66.2% on time</td>
<td>139</td>
</tr>
<tr>
<td>2016-W19</td>
<td>1,120, of them 63.0% on time</td>
<td>163</td>
</tr>
</table>

**Fewer handoffs, but 24 more stuck cases. How?** Handoffs count only new transfers. Stuck cases also include older ones
that got no update for 20 working hours. So first look at the oldest cases of each team, before you say that people
are missing. And somebody may have worked on a case without writing it down.

## 🧰 Tools I used, and why

I kept the list short. Every tool has a real job here:

<table>
<tr>
<th width="180" align="left">Tool</th>
<th width="330" align="left">Why it is here</th>
<th width="330" align="left">Its job in one word</th>
</tr>
<tr>
<td>🐍 Python and pandas</td>
<td>Can read 140,000 lines of data in about a second</td>
<td>Counting</td>
</tr>
<tr>
<td>🖥️ Streamlit</td>
<td>Turns Python code into a web page, without a separate website</td>
<td>Showing</td>
</tr>
<tr>
<td>📊 Altair</td>
<td>Draws the charts, and shows details when you point at them</td>
<td>Drawing</td>
</tr>
<tr>
<td>✅ pytest and Ruff</td>
<td>Check that the answers are right and the code is tidy</td>
<td>Checking</td>
</tr>
<tr>
<td>⚙️ GitHub Actions</td>
<td>Runs all checks after every change, on Linux and Windows</td>
<td>Repeating</td>
</tr>
</table>

**Why is there no AI model inside?** The brief is made of fixed sentences and numbers. So the same week always
gives the same page, every number can be checked, and no data leaves the computer.

## 🚀 Try it yourself

You need Python 3.13. The data is already here.

```bash
git clone https://github.com/rubak714/handofflens.git
cd handofflens
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

To write the brief for one week:

```bash
python -m handofflens brief 2016-W19
```

To run the tests:

```bash
pip install -r requirements-dev.txt
pytest
```

You can also use [your own data](docs/DATA.md#your-own-log).

## 🎓 What I learned and my proof

These are the three lessons of this project:

1. **Look at the few very bad cases, not only at the average.** The average looked fine.
2. **Getting better is not always a success.** Sometimes it is only luck.
3. **Green tests are not enough.** Six mistakes were found by reading the results with a doubt. They are in the
   [debug log](docs/04-debug-log.md).

And this is my proof. It says "open" until I have really done it:

<table>
<tr>
<th width="180" align="left">My part</th>
<th width="330" align="left">What I will do</th>
<th width="330" align="left">Status</th>
</tr>
<tr>
<td>✍️ My own code</td>
<td><a href="docs/03-my-contribution.md">One small function</a> that decides when to send a reminder, with two tests</td>
<td>⬜ Open</td>
</tr>
<tr>
<td>▶️ My own run</td>
<td>Start the project on my computer and add my screenshot</td>
<td>⬜ Open</td>
</tr>
<tr>
<td>🧠 My own decision</td>
<td>Read the <a href="docs/02-decisions.md">four decisions</a> and say where I disagree</td>
<td>⬜ Open</td>
</tr>
<tr>
<td>🎤 My own words</td>
<td>Explain the project without help</td>
<td>⬜ Open</td>
</tr>
</table>

## 🔭 What is left

- Do my four open parts above.
- Try it with a log from another kind of team, for example sales. That is only an idea today.
- Ask somebody who runs a help desk whether the weekly page would really help.

## 🙋 Who did what

I am Rubaiya. I have a Master's degree in IT and I live in Germany. We are both honest about who did what:

<table>
<tr>
<th width="180" align="left">Job</th>
<th width="330" align="left">What was done</th>
<th width="330" align="left">Who</th>
</tr>
<tr>
<td>🎯 Goal and rules</td>
<td>Chose a project for operations roles, and asked for honest credit and simple language</td>
<td>🙋 Rubaiya</td>
</tr>
<tr>
<td>💡 Idea and data</td>
<td>Suggested measuring handoffs, and found the public log</td>
<td>🤖 Claude</td>
</tr>
<tr>
<td>💻 Code and tests</td>
<td>Wrote the program, the tests and the five experiments</td>
<td>🤖 Claude</td>
</tr>
<tr>
<td>📥 Weekly numbers for Excel</td>
<td>Added the CSV download and its tests</td>
<td>🤖 Codex from OpenAI</td>
</tr>
<tr>
<td>📝 Texts and pictures</td>
<td>Wrote the first version of all pages, this one too</td>
<td>🤖 Claude</td>
</tr>
<tr>
<td>✅ Reading and checking</td>
<td>Goes through every part and changes what is not right</td>
<td>🙋 Rubaiya, open</td>
</tr>
</table>

**Thank you, Claude.** Claude is an AI assistant made by Anthropic. More details are on the page
[AI assistance](docs/AI_ASSISTANCE.md).

**Thank you also** to Claudio Amaral, Marcelo Fantinato and Sarajane Peres for the
[data](https://doi.org/10.24432/C57S4H) (CC BY 4.0), to [Destatis](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/04/PD26_148_624.html)
for the hourly costs, and to the authors of these [coding rules](https://github.com/multica-ai/andrej-karpathy-skills).

[MIT License](LICENSE)
