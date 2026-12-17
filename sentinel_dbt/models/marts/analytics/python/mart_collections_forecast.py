# Day 12: mart_collections_forecast.py, actuals and the 13-week forecast in one table, for one chart
def model(dbt, session):
    import pandas as pd

    from sentinel import m6_forecast

    y = m6_forecast.weekly_collections(dbt.ref("fct_payment").df())
    actual = y.rename("actual_lakh").rename_axis("week_ending").reset_index()
    return pd.concat([actual, m6_forecast.forecast(y)], ignore_index=True)
