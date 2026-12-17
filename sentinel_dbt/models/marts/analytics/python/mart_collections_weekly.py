# Day 12: mart_collections_weekly.py
def model(dbt, session):
    from sentinel import m6_forecast

    y = m6_forecast.weekly_collections(dbt.ref("fct_payment").df())
    return y.rename("collections_lakh").rename_axis("week_ending").reset_index()
