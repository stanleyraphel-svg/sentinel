"""make idempotence: rerun fct_payment incrementally and prove nothing changed."""
import os
import subprocess

import duckdb

DB = os.path.join(os.environ["SENTINEL_HOME"], "data", "sentinel.duckdb")
QUERY = "SELECT count(*), sum(amount_inr), count(DISTINCT payment_id) FROM marts.fct_payment"


def snapshot():
    with duckdb.connect(DB, read_only=True) as con:
        return con.sql(QUERY).fetchall()[0]


before = snapshot()
subprocess.run(["dbt", "run", "--project-dir", "sentinel_dbt", "--profiles-dir", "sentinel_dbt",
                "--select", "fct_payment"], check=True)
after = snapshot()
print("before", before, "after", after)
assert before == after, "an incremental rerun changed fct_payment"