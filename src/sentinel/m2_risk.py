"""M2: which counsellors are mis-selling, and which new enrolments are at risk."""
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score, brier_score_loss

from .stats import ols_cluster

PROMISE = r"guarantee|pakka|100%|refund anytime|refund kabhi bhi|salary hike"


def eb_shrink(k, n):
    """Beta-binomial empirical Bayes (method of moments): pull small samples toward the mean."""
    k, n = np.asarray(k, float), np.asarray(n, float)
    m = k.sum() / n.sum()
    var_obs = np.average((k / n - m) ** 2, weights=n)
    var_binom = m * (1 - m) * np.mean(1 / n)             # spread you'd see from noise alone
    var_true = max(var_obs - var_binom, 1e-6)
    ab = m * (1 - m) / var_true - 1                       # prior strength = alpha + beta
    return (k + m * ab) / (n + ab), m, ab


def funnel_limits(m, n, z):
    se = np.sqrt(m * (1 - m) / np.asarray(n, float))
    return m - z * se, m + z * se


def counsellor_risk(enr, audits, nps):
    g = enr.groupby("counsellor_id").agg(n=("enrolment_id", "size"), k=("is_refund_14d", "sum"))
    g["refund14_raw"] = g["k"] / g["n"]
    g["refund14_eb"], m, _ = eb_shrink(g["k"], g["n"])
    g["lo95"], g["hi95"] = funnel_limits(m, g["n"], 1.96)
    g["lo998"], g["hi998"] = funnel_limits(m, g["n"], 3.09)
    a = audits.assign(promise=audits["transcript_snippet"].str.contains(PROMISE, case=False, regex=True))
    pa = a.groupby("counsellor_id").agg(n_aud=("audit_id", "size"), k_prom=("promise", "sum"),
                                         fatal_rate=("fatal_flag", "mean"))
    pa["promise_eb"], _, _ = eb_shrink(pa["k_prom"], pa["n_aud"])
    s = nps.merge(enr[["enrolment_id", "counsellor_id"]], on="enrolment_id")
    s["detractor"] = s["nps_score"] <= 6
    pn = s.groupby("counsellor_id").agg(n_nps=("response_id", "size"), k_det=("detractor", "sum"))
    pn["detractor_eb"], _, _ = eb_shrink(pn["k_det"], pn["n_nps"])
    r = g.join(pa).join(pn)

    def z(x):
        return (x - x.mean()) / x.std()

    r["risk_score"] = (z(r["refund14_eb"]) + z(r["promise_eb"]) + z(r["detractor_eb"])) / 3
    return r.sort_values("risk_score", ascending=False)


def tenure_effect(enr):
    """The planted zero: tenure looks protective until you compare within team AND month."""
    d = enr.dropna(subset=["tenure_months", "team_id"])
    y = d["is_refund_30d"].astype(float).to_numpy()
    ten = d["tenure_months"].to_numpy() / 12
    X0 = np.column_stack([np.ones(len(d)), ten])
    team = pd.get_dummies(d["team_id"], drop_first=True).to_numpy(float)
    month = pd.get_dummies(d["enrol_month"], drop_first=True).to_numpy(float)   # tenure also grows with time
    X1 = np.column_stack([X0, team, month])
    cl = d["team_id"].to_numpy()
    naive = ols_cluster(y, X0, cl)
    within = ols_cluster(y, X1, cl)
    return {"naive": [v[1] for v in naive], "within_team_month": [v[1] for v in within]}   # beta, se, lo, hi


def plot_funnel(r, path="assets/m2_funnel.png", top=12):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    m = r["k"].sum() / r["n"].sum()
    n = np.linspace(r["n"].min(), r["n"].max(), 200)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for z, style in [(1.96, "--"), (3.09, ":")]:
        lo, hi = funnel_limits(m, n, z)
        ax.plot(n, 100 * hi, "k" + style, lw=1, label=f"{'95' if z < 2 else '99.8'}% limit")
        ax.plot(n, 100 * np.clip(lo, 0, None), "k" + style, lw=1)
    flagged = r.index[:top]
    ax.scatter(r["n"], 100 * r["refund14_raw"], s=14, c=np.where(r.index.isin(flagged), "#C44E52", "#8C8C8C"))
    ax.axhline(100 * m, color="#4C72B0", lw=1)
    ax.set_xlabel("Enrolments per counsellor")
    ax.set_ylabel("Refund within 14 days, %")
    ax.set_title(f"Red = top {top} on the combined risk score")
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    return path


# ---------- M2b: score every new enrolment on day 0 ----------
TRAIN_END, TEST_START, TEST_END = "2025-10-01", "2026-01-01", "2026-06-01"


def day0_features(enr, counsellor_stats):
    """Only facts known at the moment of enrolment. Counsellor stats come from the PAST only."""
    X = pd.DataFrame({
        "down_payment_pct": enr["down_payment_pct"],
        "discount_pct": enr["discount_pct"],
        "over_approved": (enr["unapproved_discount_inr"] > 0).astype(int),
        "list_price_k": enr["list_price_inr"] / 1000,
        "month_end": (enr["enrol_ts"].dt.day > enr["enrol_ts"].dt.days_in_month - 3).astype(int),
    }, index=enr.index)
    X = X.join(pd.get_dummies(enr[["payment_plan", "lead_source"]], dtype=int))
    cs = enr[["counsellor_id"]].join(counsellor_stats, on="counsellor_id")
    X["cns_refund14_eb"] = cs["refund14_eb"].to_numpy()
    X["cns_promise_eb"] = cs["promise_eb"].to_numpy()
    return X


def train_refund_model(enr, audits, nps):
    past = enr[enr["enrol_ts"] < TRAIN_END]
    stats_past = counsellor_risk(past, audits[audits["audited_at"] < TRAIN_END],
                                 nps[pd.to_datetime(nps["responded_at"]) < TRAIN_END])
    test = enr[(enr["enrol_ts"] >= TEST_START) & (enr["enrol_ts"] < TEST_END)]
    Xtr, ytr = day0_features(past, stats_past), past["is_refund_30d"].astype(int)
    Xte = day0_features(test, stats_past).reindex(columns=Xtr.columns, fill_value=0)
    yte = test["is_refund_30d"].astype(int)
    base = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15,
                                          l2_regularization=1.0, random_state=0)
    model = CalibratedClassifierCV(base, method="isotonic", cv=3).fit(Xtr, ytr)
    p = model.predict_proba(Xte)[:, 1]
    imp = permutation_importance(model, Xte, yte, scoring="average_precision", n_repeats=5, random_state=0)
    report = {"base_rate": yte.mean(), "pr_auc": average_precision_score(yte, p),
              "brier": brier_score_loss(yte, p),
              "calibration": pd.DataFrame({"p": p, "y": yte.to_numpy()}).groupby(pd.qcut(p, 5, duplicates="drop"),
                                                                                observed=True).mean(),
              "importance": pd.Series(imp.importances_mean, Xte.columns).sort_values(ascending=False)}
    return model, test.assign(p_refund=p), report


def review_queue(scored, review_cost=1500, save_rate=0.10):
    """Call back an enrolment only when the expected rupees saved beat the cost of the call."""
    exposure = scored["net_price_inr"] * np.where(scored["payment_plan"] == "emi",
                                                  scored["down_payment_pct"] + (1 - scored["down_payment_pct"]) / 12, 1.0)
    ev = scored["p_refund"] * exposure * save_rate - review_cost
    return scored.assign(expected_value_inr=ev.round()).query("expected_value_inr > 0").sort_values(
        "expected_value_inr", ascending=False)
