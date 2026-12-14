"""M3: did the expectation-setting script cut refunds, and by how much?"""
import numpy as np
import pandas as pd

from .stats import ols_cluster

BASE = (-12, -7)     # base window, in months relative to go-live: far enough back that e = -6..-1 are real placebos
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(.5), np.sqrt(.5), 1, np.sqrt(1.5)])   # wild weights for few clusters


def team_month_panel(enr, teams, last_month="2026-05-01"):
    """One row per team x month. June 2026 is dropped: its 30-day refund window isn't over yet."""
    d = enr.assign(enrol_month=pd.to_datetime(enr["enrol_month"]))      # DuckDB DATE -> datetime64
    d = d[d["enrol_month"] <= last_month]
    p = d.groupby(["team_id", "enrol_month"]).agg(n=("enrolment_id", "size"),
                                                  y=("is_refund_30d", "mean")).reset_index()
    months = sorted(p["enrol_month"].unique())
    p["t"] = p["enrol_month"].map({m: i for i, m in enumerate(months)})
    go = pd.to_datetime(teams.set_index("team_id")["go_live_date"])
    p["g"] = p["team_id"].map(go).map({m: i for i, m in enumerate(months)})   # NaN = never treated
    p["y"] = 100 * p["y"]                                                     # percentage points
    return p


def naive_pre_post(p):
    tr = p[p["g"].notna()]
    return tr.loc[tr["t"] >= tr["g"], "y"].mean() - tr.loc[tr["t"] < tr["g"], "y"].mean()


def twfe(p):
    D = ((p["g"].notna()) & (p["t"] >= p["g"])).astype(float)
    X = np.column_stack([np.ones(len(p)), D,
                         pd.get_dummies(p["team_id"], drop_first=True).to_numpy(float),
                         pd.get_dummies(p["t"], drop_first=True).to_numpy(float)])
    b, _se, lo, hi = ols_cluster(p["y"], X, p["team_id"].to_numpy())
    return b[1], lo[1], hi[1]


def _group_time(p, window):
    """Treated-minus-never-treated change for every cohort, plus each team's influence on the result.
    window(g, T) returns the event-time months to average for cohort g (None if unavailable)."""
    y = p.pivot(index="team_id", columns="t", values="y")
    g_of = p.groupby("team_id")["g"].first()
    never = g_of[g_of.isna()].index
    cohorts = g_of.dropna().groupby(g_of.dropna()).groups
    T = p["t"].max()
    parts, psi = [], pd.Series(0.0, index=y.index)
    for g, members in cohorts.items():
        months = window(int(g), T)
        if months is None:
            continue
        base = range(int(g) + BASE[0], int(g) + BASE[1] + 1)
        delta = y[list(months)].mean(axis=1) - y[list(base)].mean(axis=1)
        dt, dc = delta[list(members)], delta[never]
        parts.append((len(members), dt.mean() - dc.mean(), dt - dt.mean(), dc - dc.mean()))
    N = sum(n for n, *_ in parts)
    est = sum(n / N * a for n, a, *_ in parts)
    for n, _, rt, rc in parts:
        psi[rt.index] += (n / N) * rt / len(rt)
        psi[rc.index] -= (n / N) * rc / len(rc)
    return est, psi


def wild_ci(est, psi, B=4999, seed=0):
    v = np.random.default_rng(seed).choice(WEBB, size=(B, len(psi)))
    draws = v @ psi.to_numpy()
    return est - np.quantile(draws, 0.975), est - np.quantile(draws, 0.025)


def att_long_run(p):
    """Headline estimate: average effect from month 2 after go-live onward."""
    est, psi = _group_time(p, lambda g, T: range(g + 2, T + 1) if g + 2 <= T else None)
    return (est, *wild_ci(est, psi))


def pretrend_average(p):
    """ONE joint placebo: the average 'effect' over the 6 months BEFORE go-live. Should be ~0.
    (Six separate 95% tests would reject at least once ~26% of the time by luck alone.)"""
    est, psi = _group_time(p, lambda g, T: range(g - 6, g))
    return (est, *wild_ci(est, psi))


def event_study(p, events=range(-6, 13)):
    rows = []
    for e in events:
        est, psi = _group_time(p, lambda g, T, e=e: [g + e] if g + e <= T else None)
        rows.append((e, est, *wild_ci(est, psi)))
    return pd.DataFrame(rows, columns=["event_month", "att_pp", "lo95", "hi95"])


def plot_event_study(es, path="assets/m3_event_study.png"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.errorbar(es["event_month"], es["att_pp"], yerr=[es["att_pp"] - es["lo95"], es["hi95"] - es["att_pp"]],
                fmt="o", color="#4C72B0", ecolor="#9DB2D9", capsize=3)
    ax.axhline(0, color="k", lw=0.8)
    ax.axvline(-0.5, color="#C44E52", ls="--", lw=1)
    ax.set_xticks(es["event_month"])
    ax.set_xlabel("Months since the team's go-live")
    ax.set_ylabel("Effect on 30-day refund rate, pp")
    ax.set_title("Flat before go-live, growing after it")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    return path  
