# X-Insurance Complaints & Complaints Intelligence

![Insurance cover image](images/insurance_img.jpeg)

**Role:** Operations Data Analyst
**Business context:** X-Insurance wants to identify the operational "bottlenecks" in its complaint-resolution process and improve customer satisfaction (`ClientSatisfaction`). This project builds a cleaned, joined analytics dataset from the raw complaints system and answers 10 strategic questions ("Golden Questions") about efficiency, root causes, broker/channel performance, backlog, geography, and customer segments — ending in a set of concrete, data-backed recommendations.

## Data model

The source (`data/raw/insurance_complain.xlsx`) is a star schema with 12 sheets:

- **Fact tables:** `Complains Data` (one row per complaint) and `Status History Data` (one row per status change a complaint goes through — New → Assigned → In Progress → Outstanding → Closed).
- **Dimension tables:** `Brokers`, `Products`, `Regions`, `State Regions`, `Customers`, `Priorities`, `Statuses`, `Categories`, `Sources`, `Types`.

Key derived fields:
- `ProcessingTimeDays` = `CompletionDate - ComplainDate` (only defined for closed complaints)
- `is_open` — flags complaints with no `CompletionDate` yet (kept explicit rather than imputed)
- `ClientSatisfaction` — the primary target variable: `SAT` (satisfied), `NSA` (not satisfied), `N/A` (not yet rated)

## Repository structure

```
.
├── data/
│   ├── raw/                     # original source file, untouched
│   │   └── insurance_complain.xlsx
│   └── processed/               # ETL output (generated, not hand-edited)
│       ├── complaints_fact_wide.csv / .parquet
│       └── status_history_long.csv / .parquet
├── notebook/
│   ├── data_cleaning.ipynb      # QC checks, null handling, referential integrity
│   └── golden_questions.ipynb   # all 10 Golden Questions, charts, findings
├── src/
│   └── etl.py                   # loads raw data, builds the star-schema join, writes processed datasets
├── recommendations.md           # final recommendations, tied back to specific findings
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate        # .venv\Scripts\activate on Windows
pip install -r requirements.txt
python -m ipykernel install --user --name=.venv --display-name="Python (.venv)"
```
In your notebook editor, select the `.venv` kernel before running any notebook.

## Running the pipeline

```bash
python src/etl.py
```
This reads all 12 sheets from `data/raw/insurance_complain.xlsx`, validates every join (row counts are asserted to stay constant — no silent fan-out from duplicate dimension keys), computes `ProcessingTimeDays` / `is_open` / status-transition durations, and writes both `.csv` and `.parquet` versions of two analysis-ready tables to `data/processed/`.

Then open the notebooks in order:
1. **`notebook/data_cleaning.ipynb`** — documents the cleaning decisions (null handling, referential integrity checks, category-name standardization) and the actual bugs those checks caught.
2. **`notebook/golden_questions.ipynb`** — answers all 10 Golden Questions with tables and charts, each ending in a "Findings" note that states what the data actually shows (including a couple of honest null/limited-data results, not just favorable findings).

## The 10 Golden Questions (summary)

| # | Question | Headline finding |
|---|---|---|
| 1 | Efficiency: processing time by Type/Priority | "Urgent" complaints often take *longer* than Non Urgent for Court Order, Written, and Email types |
| 2 | Root cause: highest-NSA category | `DISCLAIMER OF DISMISSAL` = 72.3% NSA, ~7x the 10.7% baseline |
| 3 | Broker/channel performance | Network-level (Bancassurance/Brokers/Direct) differences are negligible; channel-level `MKG` stands out at 14.6% NSA |
| 4 | Backlog >30 days | 22 of 50 open complaints have been stuck in IN PROGRESS/OUTSTANDING since ~2020 |
| 5 | Regional heatmap (per 1000 customers) | Kansas, Georgia, Missouri run 15-30% above baseline; effect disappears at the broader region level |
| 6 | Reimbursement vs. satisfaction | Cannot be reliably answered — `ExpectedReimbursement` is populated for only 13 of 13,846 complaints |
| 7 | Source channel efficiency | Call Center is fastest (8.8 days) but has the worst satisfaction (31.4% NSA) — speed ≠ quality |
| 8 | Journey bottlenecks | `ASSIGNED TO` is the biggest average bottleneck (8.4 days); `OUTSTANDING` is bimodal — fast for most, permanently stuck for a few |
| 9 | Product sentiment | `Capital Accumulation` drives 37% of all complaint volume; NSA rate is flat across products |
| 10 | Customer segment / Urgent complaints | No meaningful demographic skew — age, gender, marital status don't predict urgency |

Full analysis, methodology notes, and charts for each question are in `notebook/golden_questions.ipynb`.

## Recommendations

Four concrete, quantified recommendations are in **[`recommendations.md`](./recommendations.md)**, each tied back to specific findings above:

1. Investigate and fix the "Dismissal" complaint categories (Q2)
2. Audit Call Center for resolution quality, not just speed (Q7)
3. Close the data-integrity gap in the 22 orphaned backlog complaints (Q4, Q8)
4. Fix the "Urgent" priority flag so it actually predicts faster handling (Q1, Q10)

Combined, Recommendations 1 and 2 alone are estimated to reduce total dissatisfied (NSA) complaints by roughly 17%, moving overall satisfaction from 89.3% to approximately 91.1% on current volume.

## Deliverables status

- [x] Data transformation (cleaning, null handling, category standardization) — `notebook/data_cleaning.ipynb`
- [x] All 10 Golden Questions answered with visualizations — `notebook/golden_questions.ipynb`
- [x] Recommendations (≥3 actions) — `recommendations.md`
- [ ] Dashboard (Executive Summary + Operations Drill-down) — in progress
