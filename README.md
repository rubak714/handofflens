# HandoffLens

**Where does work wait between teams?** HandoffLens reads the log of a ticket system, finds the cases that
got stuck between two teams, and writes a one-page brief for a COO: what to decide, who owns it, and how
we will know that it worked.

[![CI](https://github.com/rubak714/handofflens/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/handofflens/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-3-150458?logo=pandas&logoColor=white)
![Streamlit](https://img.shields.io/badge/streamlit-dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Real anonymous data](https://img.shields.io/badge/data-real%2C%20anonymous-0F766E)
![Costs are assumptions](https://img.shields.io/badge/costs-assumptions-BE185D)
[![License: MIT](https://img.shields.io/badge/license-MIT-6D28D9)](LICENSE)

> [!IMPORTANT]
> **The incidents are real, the project is not.** The log comes from an unnamed IT company and is public. I
> never worked there, nothing was changed there, and no money was saved. Every euro is an assumption. An AI
> assistant wrote most of this, and I say [exactly which parts](docs/AI_ASSISTANCE.md).

## 📊 Results

<!-- results:start -->
| Question | Result |
|---|---:|
| Handoffs between teams | 18,856 in 24,644 cases |
| Picked up within 4 working hours | 62% |
| **Handoffs left alone for over a working week** | **5% of handoffs, 65% of all waiting** |
| Sent straight back to the sender | 3,637 (19%) |
| Assumed cost, not measured | €173k to €774k |
<!-- results:end -->

`python -m experiments.run` writes these numbers, nobody types them.
