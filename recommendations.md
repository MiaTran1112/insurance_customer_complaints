# X-Insurance Complaints Intelligence — Recommendations

**Prepared by:** Operations Data Analyst
**Basis:** Analysis of 13,846 complaints and 11,558 status-history events across the 10 Golden Questions (see `notebook/golden_questions.ipynb` for full analysis and charts)

## Baseline, for reference

- Overall satisfaction rate among rated complaints: **89.3% SAT / 10.7% NSA** (6,867 SAT, 820 NSA, out of 7,687 rated; 6,159 complaints — 44.5% — remain unrated)
- Mean processing time: **12.9 days** (median 7.0 days)
- 50 complaints are currently open; 22 of those have been sitting untouched in `IN PROGRESS`/`OUTSTANDING` for roughly 6+ years

---

## Recommendation 1 — Investigate and fix the "Dismissal" complaint categories

**Finding (Q2):** `DISCLAIMER OF DISMISSAL` has a 72.3% NSA rate (112 of 155 rated) — nearly **7x** the 10.7% baseline. `INDEPENDENT DISMISSAL` runs 54.5% (24 of 44 rated) — roughly **5x** baseline. Both are far outside the range of ordinary variation seen across the other 54 categories.

**Action:** Pull a sample of 20-30 complaints from these two categories and have a claims/policy specialist review them for a common root cause — likely candidates are unclear dismissal criteria, inconsistent application of policy terms, or a communication gap when a claim or policy is declined. Update the underlying process or communication template based on what's found, and re-measure the NSA rate for these categories after 90 days.

**Expected impact:** If these two categories were brought down to the overall baseline NSA rate, the total NSA count would fall from 820 to roughly **683** — a **~17% reduction in total dissatisfied customers**, the single largest lever identified in this analysis.

**Owner / Timeline:** Claims policy team; root-cause review within 30 days, process fix within 90 days, re-measurement at 6 months.

---

## Recommendation 2 — Audit Call Center for resolution quality, not just speed

**Finding (Q7):** `Call Center` is the *fastest* intake channel to close (8.8 days mean) but has one of the *worst* satisfaction outcomes: **31.4% NSA**, nearly 3x baseline. By contrast, `Bank HQ` and `Company HQ` are both fast **and** well-rated (8.2% and 8.5% NSA). This pattern — fast but poorly resolved — suggests complaints may be getting closed prematurely to meet handle-time targets rather than being genuinely resolved.

**Action:** Review a sample of closed Call Center complaints against their resolution notes to check whether the customer's issue was actually addressed before closing. If handle-time targets exist for this channel, consider adding a resolution-quality metric alongside speed (e.g. a follow-up satisfaction check before final closure) rather than optimizing for speed alone. Apply the same review to `CRO`, which is underperforming on *both* dimensions at once (16.1 days mean, 36.0% NSA — the worst combination found in the dataset).

**Expected impact:** Bringing Call Center's NSA rate down to baseline would prevent roughly **22 additional NSA outcomes** on current volume; fixing CRO addresses a smaller-volume but doubly-underperforming channel.

**Owner / Timeline:** Call center operations lead; process audit within 60 days, revised quality metric live within 6 months.

---

## Recommendation 3 — Close the data-integrity gap in the 22 orphaned backlog complaints

**Finding (Q4 + Q8):** 22 of the 50 currently open complaints have been sitting in `IN PROGRESS` or `OUTSTANDING` status for **roughly 6+ years** with no further status update — since 2020. Q8 shows this is a bimodal pattern: most complaints that pass through these statuses move on within days, but a small minority never move at all. This is very unlikely to be a normal processing delay; it looks like either a data-logging failure (resolved but never formally closed) or a genuinely abandoned case.

**Action:** Manually audit these 22 specific complaint IDs (identified in `notebook/golden_questions.ipynb`, Q4 section) to determine which. For records that were actually resolved, correct the system status. For any that are genuinely unresolved, escalate immediately — a 6-year-old open insurance complaint carries real regulatory and reputational risk regardless of root cause.

**Expected impact:** Directly resolves the most extreme backlog cases in the dataset and prevents them from silently skewing any future backlog/SLA reporting.

**Owner / Timeline:** Operations manager; audit and resolution within 30 days (this is the most time-sensitive recommendation given how long these have already been open).

---

## Recommendation 4 — Fix the "Urgent" priority flag so it actually predicts faster handling

**Finding (Q1 + Q10):** For several complaint types — `Court Order` (31.6 vs. 25.8 days), `Written` (23.3 vs. 20.2 days), and `Email` (14.2 vs. 8.1 days) — complaints marked **Urgent take *longer* to close than Non Urgent ones**, the opposite of the intended effect. Q10 confirms this isn't explained by who files Urgent complaints: customer age, gender, and marital status show no meaningful difference between Urgent and Non Urgent complaints, so the problem is process-side, not customer-side.

**Action:** Audit whether Urgent-flagged complaints are actually being routed through an expedited queue or SLA at intake, particularly for the Court Order, Written, and Email channels. If no expedited process exists in practice, either build one or reconsider how the Urgent flag is assigned so it isn't creating a false expectation of faster service.

**Expected impact:** Restoring a real speed advantage for Urgent complaints is a leading indicator for satisfaction — customers who flag something as urgent and then wait longer than a routine case are a predictable source of frustration even before the NSA/SAT rating is recorded.

**Owner / Timeline:** Process/operations team; SLA audit within 45 days, fix or flag-criteria revision within 6 months.

---

## Secondary opportunity (worth tracking, not a top-4 priority)

**`MKG` distribution channel** (Q3) has the highest NSA rate among finer-grained channels at 14.6%, versus 8.9% for the best channel (`XPA`). Smaller gap than Recommendations 1-2, but worth a lighter-touch review (e.g. training refresh) alongside the main initiatives above.

---

## Summary: combined potential impact

Recommendations 1 and 2 alone, if fully realized, would reduce total NSA complaints from **820 to approximately 683** — moving the overall satisfaction rate from **89.3% to roughly 91.1%** on current volume. Recommendation 3 addresses the most severe operational/compliance risk in the dataset regardless of its effect on the aggregate SAT rate. Recommendation 4 targets a process credibility issue that likely has downstream effects on satisfaction beyond what a single metric captures.
