# Day 11: mart_nps_drivers.py
def model(dbt, session):
    from sentinel import m5_voc

    n = dbt.ref("fct_nps").df()
    cols = ["rate_content", "rate_faculty", "rate_support", "rate_career_services", "rate_value_for_money"]
    w = m5_voc.relative_weights(n[cols].astype(float), n["nps_score"].astype(float))
    return w.rename("weight").rename_axis("driver").reset_index()
