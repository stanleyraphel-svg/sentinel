"""M4: who stops paying their EMIs, and how many rupees are at risk."""
import numpy as np
import pandas as pd

HORIZON = pd.Timestamp("2026-07-01")
GRACE = pd.Timedelta(days=7)


def emi_survival_table(enr, pay, sch, horizon=HORIZON):
    """One row per EMI learner. T = instalment at which default began (event) or last observed (censored)."""
    emi = enr[(enr["payment_plan"] == "emi") & ~enr["is_refunded"]]
    s = sch[(sch["instalment_no"] > 0) & sch["enrolment_id"].isin(emi["enrolment_id"])]
    clean = pay[~pay["is_duplicate_capture"] & ~pay["is_orphan"] & (pay["instalment_no"] > 0)]
    s = s.merge(clean[["enrolment_id", "instalment_no"]].assign(paid=1), how="left",
                on=["enrolment_id", "instalment_no"]).fillna({"paid": 0})
    s["due_obs"] = s["due_ts"] < horizon - GRACE                     # due long enough ago to judge
    g = s.groupby("enrolment_id").agg(n_due=("due_obs", "sum"), n_paid=("paid", "sum"))
    g["E"] = (g["n_paid"] <= g["n_due"] - 2).astype(int)              # two missed instalments = default
    g["T"] = np.where(g["E"] == 1, g["n_paid"] + 1, g["n_due"])
    g = g[g["T"] > 0].join(emi.set_index("enrolment_id")[["lead_source", "down_payment_pct", "net_price_inr"]])
    g["paid_social"] = (g["lead_source"] == "paid_social").astype(int)
    g["down_ge_30"] = (g["down_payment_pct"] >= 0.3).astype(int)
    return g


def expected_loss(S, remaining):
    """S: survival at months 0..12 (rows) per learner (columns), conditioned on being alive now.
    remaining: learners x 12 array, the balance still owed if default starts at month k = 1..12."""
    S = np.asarray(S)
    p_default_at = S[:-1] - S[1:]                                      # P(default starts at month k)
    return (p_default_at * np.asarray(remaining).T).sum(axis=0)


def revenue_at_risk(S, active, sch):
    """S: survival at months 0..12 (rows) for each active learner (columns, same order as `active`).
    Returns the expected rupees each learner will fail to pay."""
    S = np.asarray(S, float)
    T = active["T"].to_numpy().astype(int)
    cols = np.arange(S.shape[1])
    S_cond = np.where(np.arange(13)[:, None] >= T, S / S[T, cols], 1.0)   # survival given alive at month T
    inst = (sch[sch["instalment_no"] > 0]
            .pivot_table(index="enrolment_id", columns="instalment_no", values="amount_inr")
            .reindex(active.index))
    owed_from = inst[list(range(12, 0, -1))].cumsum(axis=1)[list(range(1, 13))]   # sum of instalments k..12
    return pd.Series(expected_loss(S_cond, owed_from.to_numpy()), index=active.index)
