# Metric dictionary

Generated from metrics/metrics.yml. Do not edit by hand.

| Measure | Folder | Definition | Grain | Owner |
| --- | --- | --- | --- | --- |
| Enrolments | Revenue | Number of enrolments. | enrolment | Sales operations |
| Gross Booked INR | Revenue | List price as of the enrolment date, before any discount. | enrolment | Finance |
| Net Booked INR | Revenue | Contract value after all discounts, approved or not. | enrolment | Finance |
| Approved Discount INR | Revenue | Discount up to the approved limit, in rupees of list price. | enrolment | Finance |
| Unapproved Discount INR | Revenue | Discount granted beyond the approved limit; a missing approval counts as 0% approved. | enrolment | Head of Sales Quality |
| Avg Ticket INR | Revenue | Net booked per enrolment. | derived | Finance |
| Matured Enrolments | Refunds | Enrolments at least 31 days before the data horizon, so their 30-day refund window has closed. | enrolment | Head of Sales Quality |
| Refund Rate 30d | Refunds | Share of matured enrolments refunded within 30 days. | derived | Head of Sales Quality |
| Refunded Contracts INR | Refunds | Net booked value of enrolments that were refunded at any time. | enrolment | Finance |
| Collections INR | Collections | Money received, by the day it arrived, excluding duplicate captures and orphan payments. | payment | Finance |
| Duplicate Captures INR | Collections | Money charged twice by the gateway; owed back to the learner, never revenue. | payment | Finance |
| Leads | Funnel | Distinct people who enquired, after deduplicating repeat enquiries by phone. | person | Marketing |
| Enrolled | Funnel | People who enrolled, counted in the month they first enquired. | person | Sales operations |
| Connected | Funnel | People reached on at least one connected call. | person | Sales operations |
| Paid | Funnel | Enrolled people whose first payment arrived, duplicates and orphans excluded. | person | Finance |
| Retained 30d | Funnel | Enrolled people not refunded within 30 days; final only for mature months. | person | Sales operations |
| Cohort Refunded Share | Refunds | Share of an enrolment cohort refunded by the end of month k after enrolment. | derived | Head of Sales Quality |
| Lead to Enrolment % | Funnel | Share of people who enrolled. | derived | Marketing |
| Retained 30d % | Funnel | Share of enrolled people not refunded within 30 days, mature months only. | derived | Sales operations |
| Revenue at Risk INR | Risk | Expected rupees active EMI learners will fail to pay, from the Cox survival model. | enrolment | Collections |
| Review Queue Value INR | Risk | Expected rupees saved by calling back the enrolments in the QA review queue, net of call cost. | enrolment | Head of Sales Quality |
| Leakage % of Gross | Leakage | Unapproved discounts, refunded contracts, unpaid past-due and duplicate refunds, over gross list value. Not-yet-due money is timing, not leakage. | derived | Finance |
