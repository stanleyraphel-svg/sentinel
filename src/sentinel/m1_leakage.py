"""M1: where booked revenue leaks, to the rupee."""
import pandas as pd

HORIZON = pd.Timestamp("2026-07-01")


def waterfall(enr, pay, ref, sch, horizon=HORIZON):
    clean = pay[~pay["is_duplicate_capture"] & ~pay["is_orphan"]]
    refunded = set(ref.loc[~ref["is_duplicate_refund"], "enrolment_id"])
    paid = clean.groupby(["enrolment_id", "channel", "instalment_no"])["amount_inr"].sum().rename("paid")
    s = sch.join(paid, on=["enrolment_id", "channel", "instalment_no"]).fillna({"paid": 0})
    s = s[~s["enrolment_id"].isin(refunded)]
    unpaid = s["amount_inr"] - s["paid"]
    gross = int(enr["list_price_inr"].sum())
    steps = pd.DataFrame([
        ("Gross list value", gross),
        ("Approved discounts", -int(enr["approved_discount_inr"].sum())),
        ("Unapproved discounts", -int(enr["unapproved_discount_inr"].sum())),
        ("Refunded contracts", -int(enr.loc[enr["enrolment_id"].isin(refunded), "net_price_inr"].sum())),
        ("Unpaid past due", -int(unpaid[s["due_ts"] < horizon].sum())),
        ("Not yet due", -int(unpaid[s["due_ts"] >= horizon].sum())),
        ("Duplicate refunds", -int(ref.loc[ref["is_duplicate_refund"], "amount_inr"].sum())),
    ], columns=["step", "inr"])
    retained = int(clean["amount_inr"].sum() - ref["amount_inr"].sum())
    gap = int(steps["inr"].sum()) - retained          # must be exactly 0
    steps.loc[len(steps)] = ("Retained cash", retained)
    steps["pct_of_gross"] = (100 * steps["inr"] / gross).round(2)
    return steps, gap


def exceptions(enr, pay, ref):
    loans = pay[pay["channel"] == "loan_partner"].merge(enr[["enrolment_id", "enrol_ts"]], on="enrolment_id")
    loans["days_late"] = (loans["paid_ts"].dt.normalize() - loans["enrol_ts"].dt.normalize()).dt.days
    return {
        "unapproved_discount": enr.loc[enr["unapproved_discount_inr"] > 0,
                                       ["enrolment_id", "enrol_ts", "counsellor_id", "unapproved_discount_inr"]],
        "duplicate_capture": pay[pay["is_duplicate_capture"]],
        "orphan_payment": pay[pay["is_orphan"]],
        "duplicate_refund": ref[ref["is_duplicate_refund"]],
        "late_disbursement": loans[loans["days_late"] >= 30],
    }


def plot_waterfall(steps, path="assets/m1_waterfall.png"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    v = steps["inr"].to_numpy() / 1e7                                   # ₹ crore
    bottoms = np.r_[0, np.cumsum(v[:-1])[:-1]]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(range(len(v) - 1), v[:-1], bottom=bottoms, color=["#4C72B0"] + ["#C44E52"] * (len(v) - 2))
    ax.bar(len(v) - 1, v[-1], color="#55A868")
    for i, (b, h) in enumerate(zip(np.r_[bottoms, 0], v)):
        ax.text(i, b + h if h > 0 else b, f"{h:,.1f}", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(range(len(v)), steps["step"], rotation=25, ha="right")
    ax.set_ylabel("₹ crore (simulated)")
    ax.set_title("Where booked revenue goes")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    return path
