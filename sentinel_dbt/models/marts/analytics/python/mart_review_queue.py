# M2b: call back an enrolment only when the expected rupees saved beat the cost of the call
def model(dbt, session):
    from sentinel import m2_risk

    _, scored, _ = m2_risk.train_refund_model(dbt.ref("fct_enrolment").df(), dbt.ref("fct_audit").df(),
                                              dbt.ref("fct_nps").df())
    queue = m2_risk.review_queue(scored)
    return queue[["enrolment_id", "counsellor_id", "team_id", "p_refund", "expected_value_inr"]]
