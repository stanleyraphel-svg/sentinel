# Day 9: mart_counsellor_risk.py, ranked, with the counsellor's current team for row-level security
def model(dbt, session):
    from sentinel import m2_risk

    risk = m2_risk.counsellor_risk(dbt.ref("fct_enrolment").df(), dbt.ref("fct_audit").df(),
                                   dbt.ref("fct_nps").df())
    teams = dbt.ref("dim_counsellor").df()[["counsellor_id", "current_team_id"]]
    out = risk.reset_index().assign(risk_rank=lambda d: range(1, len(d) + 1))
    return out.assign(is_flagged=out["risk_rank"] <= 12).merge(teams, on="counsellor_id", how="left")
