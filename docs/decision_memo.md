# SENTINEL: three decisions on revenue integrity

*Decision memo · Stanley Raphel · December 2026. All figures are simulated: synthetic data, seed 42, scale factor 1 (5.1M rows, Jan 2024 – Jun 2026). Every number below comes from a tested dbt mart, and every method was checked against a sealed answer key (see Validation).*

## Headline

1. **Roll out the expectation-setting sales script to the six teams that don't have it.** Expected to keep about **₹4.4 crore a year** of booked revenue from being refunded (95% range ₹1.3–7.6 crore).
2. **Detect mis-selling from call transcripts, not refunds, and call back high-value enrolments.** The 12 flagged counsellors refund at **2.7× the rate** of their peers; a value-ranked call-back queue is worth about **₹37 lakh** net over five months.
3. **Close the two controllable money gaps:** lock discount approvals in the last three days of each month (**₹1.25 crore a year** of unapproved discounts, 70% of them at month-end), and require a **30% down payment** on EMI plans for paid-social leads (**₹5.44 crore** at risk among current EMI learners).

**Context.** Of ₹1,384.8 crore gross list value booked over 30 months, ₹1,054.4 crore (76.1%) is retained cash. True leakage is **10.3% of gross (₹143 crore)**: refunded contracts 7.9%, unpaid past-due 2.2%, unapproved discounts 0.23%, duplicate refunds 0.03%. Another 7.5% is "not yet due": timing, not leakage. The waterfall closes to ₹0 against the cash ledger. *(mart_leakage_waterfall)*

## Decision 1: extend the sales script

The script went live team by team in three waves (Apr, Aug, Dec 2025). A naive before/after comparison credits it with only a 1.3-point cut in the 30-day refund rate, because refunds were drifting up over the same period. Comparing each wave with never-treated teams over the same months (group-time ATT), the script cut 30-day refunds by **2.7 points** (95% CI 0.8–4.6). Before go-live, treated and untreated teams moved together (placebo −0.31, CI −1.29 to +0.67). *(mart_policy_summary, mart_policy_event_study)*

The six never-treated teams book about 7,502 enrolments a year at an average ₹2.19 lakh (₹164 crore). A 2.7-point cut keeps about **₹4.4 crore a year** of contracts from being refunded.

## Decision 2: transcript-led QA and a call-back queue

Ranked by raw refund rates, only 5 of the 12 highest-risk counsellors surface; refunds are a slow, noisy signal. Promise phrases in QA-audited calls ("placement guaranteed", "refund anytime") are fast and direct, and the combined risk score (shrunk refunds, promises, detractors) flags all 12. Their learners refund at **17.8% vs 6.7%** within 30 days, and complain about broken placement promises **7× as often** (20.3% vs 2.9% of detractor comments). *(mart_counsellor_risk, mart_voc_themes)*

A day-0 refund-risk model scores every new enrolment (PR-AUC 0.103 vs a 6.7% base rate, 1.5× better than chance). Calling back only where expected rupees saved exceed the call cost gives a queue of **3,656 enrolments worth ₹37.2 lakh** net over Jan–May 2026. *(mart_review_queue)*

A flag triggers a call review, never a penalty.

## Decision 3: discount approvals and EMI terms

1,800 enrolments received more discount than approved, **₹3.13 crore** over 30 months; **70% happened in the last three days of a month**, which points to a control gap rather than a sales problem. *(mart_recon_exceptions)* The same mart gives finance an owner list for 942 duplicate captures (₹3.64 crore owed back to learners), 707 orphan payments (₹2.79 crore unmatched) and 126 late loan disbursements (₹2.33 crore).

Among EMI learners, **paid-social leads stop paying 1.68× as often** (CI 1.55–1.81), and a **down payment of 30% or more halves the risk** (0.48, CI 0.44–0.53). Expected unpaid instalments across 8,197 active EMI learners: **₹5.44 crore**. *(mart_revenue_at_risk)*

**Cash outlook.** Collections over the next 13 weeks are forecast at **₹134.7 crore**; weeks that contain month-end days run 50–65% above normal weeks. The forecast's error is a third of a naive method's (MASE 0.62 vs 1.86) and its 80% band covered 76% of weeks in backtesting. *(mart_collections_forecast)*

## Validation

Each method was run on data with known planted effects; `tests/test_planted.py` checks them at full scale on every push (CI job `validate`).

| Planted effect | Truth | Estimate | Pass |
|---|---|---|---|
| High-pressure counsellors found (top 12) | 12 | 12 of 12 (precision 1.00) | ✅ |
| Script effect on 30-day refunds | −3.0 pp | −2.69 pp [−4.62, −0.81] | ✅ |
| Pre-trend placebo | 0 | −0.31 pp [−1.29, +0.67] | ✅ |
| Unapproved discounts | ₹3,13,20,500 | Exact match, every enrolment | ✅ |
| Duplicate captures, duplicate refunds, late disbursements | Planted ID sets | Exact match | ✅ |
| Leakage waterfall | Closes to ₹0 | Gap ₹0 | ✅ |
| EMI hazard: paid social / 30% down payment | 1.6 / 0.5 | 1.68 [1.55, 1.81] / 0.48 [0.44, 0.53] | ✅ |
| Placement-complaint lift | 7.3× | 7.0× | ✅ |
| Forecast beats naive; 80% band coverage | MASE < 1; 70–90% | 0.62 vs 1.86; 76% | ✅ |
| Tenure effect (planted zero) | 0 | −0.38 pp [−0.82, +0.07] | ✅ |

## Assumptions and risks

- **All figures are simulated.** The point is the method and its validation, not the rupee amounts.
- **Decision 1** assumes the six remaining teams respond like the treated ones. Wave 1 went to the worst teams, so the estimate compares changes, not levels. The rupee figure is contracts not refunded × average ticket and ignores partial payments.
- **Decision 2's queue value rests on two assumptions, not findings:** a ₹1,500 call costs and a call saves 10% of the enrolment's exposure. The model was trained before the script cut refunds, so it over-predicts now; it needs monitoring and periodic re-fitting.
- **Decision 3:** per-year discount figures are the 30-month total × 12/30. The ₹5.44 crore is an expected loss, not a certain one. A higher down payment may reduce conversion; that trade-off isn't modelled.
