# Day 11: mart_revenue_at_risk.py, expected rupees each active EMI learner won't pay
def model(dbt, session):
    from lifelines import CoxPHFitter

    from sentinel import m4_survival

    enr, pay, sch = dbt.ref("fct_enrolment").df(), dbt.ref("fct_payment").df(), dbt.ref("fct_schedule").df()
    d = m4_survival.emi_survival_table(enr, pay, sch)
    cph = CoxPHFitter().fit(d[["T", "E", "paid_social", "down_ge_30"]], "T", "E")
    active = d[(d["E"] == 0) & (d["T"] < 12)]
    surv = cph.predict_survival_function(active[["paid_social", "down_ge_30"]], times=range(13))
    loss = m4_survival.revenue_at_risk(surv.to_numpy(), active, sch)
    out = loss.round().rename("expected_loss_inr").rename_axis("enrolment_id").reset_index()
    return out.merge(enr[["enrolment_id", "enrol_month", "payment_plan", "team_id", "lead_source"]],
                     on="enrolment_id")
