## Day 1
- Day 0's .gitignore was missing data/ and *.duckdb; replaced it with v2's 10 lines so generated data never reaches Git.
- Pasted Makefile indents can turn into spaces; `cat -A Makefile` shows real tabs as ^I.

## Day 2
- VS Code reopened with the Jupyter and Python extensions disabled; re-enabled them and re-picked the .venv kernel.
- money.py gate matched exactly: 12000 360 0.351 / 0.0758 1019 32 50132.

## Day 3
- cli.py accidentally got write.py's code, so `make data` exited in a second with no output and no data/raw; `head -1` on each file found it.
- make data takes ~90 s at SF 0.2 on my laptop (Guidebook: ~8 s); make test = 7 passed in 47 s.

## Day 4
- `code` in the terminal failed with ENOENT on vscode-ipc sockets; fixed with `sudo loginctl enable-linger $USER` and `wsl --shutdown`.
- raw_gateway_keys failed on purpose: the gateway added `amount_paise` (paise, from 1 Mar 2025 IST) next to `amt` (rupees). Accepted the key with a dated comment; a duplicate WHERE line caused a parser error on the way.

## Day 5
- First build ran no unit tests: _unit_tests.yml had never been created. The summary line ("22 data tests, 14 view models", no "unit tests") was the clue.
- Narrowed the duplicate window from 5 to 1 minute on purpose: the unit test failed on G2 (90 s apart) before any data could; restored to 5 minutes.

## Day 6
- Star schema built: 6 dimensions, 6 facts, enforced contracts on fct_enrolment and fct_payment, 7 singular tests.
- Gates: fct_enrolment = 12,000 rows (no fan-out); dim_manager_access = 24/24/24 + 6 tester rows.

## Day 7
- DuckDB 1.x dropped relation.fetchone(); check_idempotence uses fetchall()[0]. Rerun proved idempotent: 49,913 rows / Rs 2,241,741,064 before and after.
- sqlfluff fix deleted dim_date's `as r (d)` as an "unused alias", but it named the column; restored with `-- noqa: AL05`. Always rebuild after auto-fixing.
- The answer-key guard crashed on a folder named `from remote system.sql` that dbt show creates in target/; it now skips non-files and target/.

## Day 8
- M1 as dbt Python models: logic in src/sentinel/m1_leakage.py, 5-line adapters in models/marts/analytics/python. The waterfall model raises unless it closes to Rs 0.
- Gate matched v1 exactly: exceptions 187/6/35/140/360; waterfall 276.37 -> 208.93 crore (75.60% retained). dbt show only shows 5 rows unless --limit is set.

## Day 9
- M2 counsellor risk mart. Precision@12: raw refunds 0.42, combined score 0.92, promise phrases alone 1.00.
- Planted zero confirmed: tenure -0.96 pp/yr naively, +0.09 pp [-0.80, +0.97] within team and month.
- VS Code notebooks failed ("could not register service worker"); a VS Code update + restart fixed it. Added the Day 8 and Day 9 notebooks.

## Day 10
- Switched to SF 1 for good (5.15M rows); every number from here on is at full scale.
- M3 policy marts: naive -1.34, TWFE -2.02 [-3.13, -0.91], group-time ATT -2.69 [-4.62, -0.81], pre-trend placebo -0.31 [-1.29, +0.67]. The planted truth (-3.0) is inside the ATT interval and the placebo contains 0.

## Day 11
- M4: Cox hazard ratios paid_social 1.68 [1.55, 1.81], down payment >= 30% 0.48 [0.44, 0.53] (planted 1.6 and 0.5). Revenue at risk: Rs  crore.
- M5: NMF with k=16 then merged by hand; placement-promise complaints 7x more common among the flagged counsellors' learners. Career services is the top NPS driver.

## Day 12
- M6 forecast marts: backtest over 12 rolling origins, MASE 0.62 vs seasonal naive 1.86; 80% band covered 76% of actual weeks. Fitting on log collections is what made the band honest.

## Day 13
- Validation suite: tests/test_planted.py, 9 tests, one per planted effect plus the waterfall identity; the only file that reads the answer key. make validate = 9 passed at SF 1.
- M2b refund-risk model + mart_review_queue (call back only when expected rupees saved > Rs 1,500 call cost; 10% save rate is an assumption). CI validate job switched on at SF 1.

## Day 14
- SQL casebook: 10 interview-style queries in sentinel_dbt/analyses/ (windows, QUALIFY, gaps and islands, quantiles, Pareto, fiscal-year running total), compiled and run in 06_sql_casebook.ipynb. Q06: 16 of 24 programs make up 80% of leakage, all PG Diplomas and Advanced Certificates, so leakage follows ticket size, not program.
- metrics/metrics.yml: 22 business metrics, each defined once; make dictionary writes docs/metric_dictionary.md and tests/test_metrics.py checks every entry is complete (make test = 10 passed).
- Decision memo first draft (docs/decision_memo.md) from SF 1 marts. At SF 1, M2 flags all 12 planted counsellors (precision 1.00); tenure within team and month is -0.38 pp [-0.82, +0.07], so the interval still contains 0.
- CI run #11 failed in validate with "partially initialized module sklearn.svm._base": dbt ran three Python models on 4 threads, and they imported scikit-learn for the first time in parallel. Flaky by thread timing (#10 and #12 passed with the same code). Fixed with --threads 1 for the Python models in the Makefile.
