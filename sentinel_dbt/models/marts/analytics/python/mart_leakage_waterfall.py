# mart_leakage_waterfall.py
def model(dbt, session):
    from sentinel import m1_leakage

    enr = dbt.ref("fct_enrolment").df()
    pay = dbt.ref("fct_payment").df()
    ref = dbt.ref("fct_refund").df()
    sch = dbt.ref("fct_schedule").df()
    steps, gap = m1_leakage.waterfall(enr, pay, ref, sch)
    if gap != 0:
        raise ValueError(f"the waterfall does not close: off by Rs {gap}")
    return steps.assign(step_order=range(len(steps)))          # the report sorts the waterfall by this
