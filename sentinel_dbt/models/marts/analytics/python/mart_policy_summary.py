# Day 10: mart_policy_summary.py, the four estimates side by side, as the report shows them
def model(dbt, session):
    import pandas as pd

    from sentinel import m3_causal

    p = m3_causal.team_month_panel(dbt.ref("fct_enrolment").df(), dbt.ref("dim_team").df())
    rows = [("Naive pre/post", m3_causal.naive_pre_post(p), None, None),
            ("TWFE", *m3_causal.twfe(p)),
            ("Group-time ATT", *m3_causal.att_long_run(p)),
            ("Pre-trend placebo", *m3_causal.pretrend_average(p))]
    return pd.DataFrame(rows, columns=["method", "estimate_pp", "lo95", "hi95"])
