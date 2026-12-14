# Day 10: mart_policy_event_study.py
def model(dbt, session):
    from sentinel import m3_causal

    panel = m3_causal.team_month_panel(dbt.ref("fct_enrolment").df(), dbt.ref("dim_team").df())
    return m3_causal.event_study(panel)
