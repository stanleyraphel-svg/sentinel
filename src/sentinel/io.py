"""Read the dbt marts into pandas under v1's names, so every v1 module runs unchanged."""
import os

import duckdb

DB = os.path.join(os.environ.get("SENTINEL_HOME", "."), "data", "sentinel.duckdb")
MARTS = {                                    # v1 name -> dbt mart
    "fact_enrolment": "fct_enrolment",
    "fact_payment": "fct_payment",
    "fact_refund": "fct_refund",
    "fact_schedule": "fct_schedule",
    "dim_team": "dim_team",
    "fact_nps": "fct_nps",
    "fact_audit": "fct_audit",
}


def load_gold(db=DB):
    with duckdb.connect(db, read_only=True) as con:
        return {v1: con.sql(f"SELECT * FROM marts.{mart}").df() for v1, mart in MARTS.items()}
