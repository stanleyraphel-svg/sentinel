"""Day 2: enrolments and every rupee that moves. All money is integer rupees."""
import numpy as np
import pandas as pd

from .entities import HORIZON, MONTHS, WAVE_START, team_at

MONTH_END_WEIGHT = 2.69          # effect 7a: last 5 days of a month carry ~35% of enrolments
SOURCES = ["organic", "paid_search", "paid_social", "referral", "webinar"]


def sample_enrol_times(rng, n):
    idx = np.arange(len(MONTHS))
    w = 1.015 ** idx                                            # steady growth
    w[[m.month in (10, 11) for m in MONTHS]] *= 0.8            # effect 7b: festive dip
    m = rng.choice(len(MONTHS), n, p=w / w.sum())
    L = MONTHS[m].days_in_month.to_numpy()
    total = (L - 5) + 5 * MONTH_END_WEIGHT                      # inverse-CDF over weighted days
    x = rng.random(n) * total
    day = np.where(x < L - 5, np.floor(x) + 1, L - 5 + np.floor((x - (L - 5)) / MONTH_END_WEIGHT) + 1)
    day = np.minimum(day, L).astype(int)
    ts = (MONTHS[m].to_timestamp() + pd.to_timedelta(day - 1, "D")
          + pd.to_timedelta(rng.integers(10 * 60, 21 * 60, n), "min"))   # 10:00-21:00 IST
    return m, ts


def make_enrolments(rng, sf, counsellors, programs):
    n = round(60_000 * sf)
    m, ts = sample_enrol_times(rng, n)
    e = pd.DataFrame({"enrol_ts": ts, "_m": m}).sort_values("enrol_ts", ignore_index=True)
    e.insert(0, "enrolment_id", [f"E{i:07d}" for i in range(1, n + 1)])
    e["counsellor_id"] = rng.choice(counsellors["counsellor_id"], n)
    e["_team_id"] = team_at(counsellors, e["counsellor_id"], e["_m"])
    e["_hp"] = counsellors.set_index("counsellor_id").loc[e["counsellor_id"], "_high_pressure"].to_numpy()
    e["program_id"] = rng.choice(programs["program_id"].unique(), n)
    prices = programs.assign(valid_from=pd.to_datetime(programs["valid_from"]))
    e = pd.merge_asof(e, prices[["program_id", "valid_from", "list_price_inr"]].sort_values("valid_from"),
                      left_on="enrol_ts", right_on="valid_from", by="program_id").drop(columns="valid_from")
    e["lead_source"] = rng.choice(SOURCES, n, p=[.25, .25, .25, .15, .10])
    e["payment_plan"] = rng.choice(["upfront", "emi", "loan"], n, p=[.35, .40, .25])
    e["down_payment_pct"] = np.select(
        [e["payment_plan"] == "emi", e["payment_plan"] == "loan"],
        [rng.choice([.1, .2, .3, .4], n, p=[.3, .3, .25, .15]), rng.choice([.1, .2], n)], 1.0)
    approved = np.where(rng.random(n) < 0.6, rng.choice([5, 10, 15], n), 0)
    applied = approved.copy()
    # Effect 3: 3% get more discount than approved; 70% of those in the last 3 days of a month.
    k = round(0.03 * n)
    month_end = (e["enrol_ts"].dt.day > e["enrol_ts"].dt.days_in_month - 3).to_numpy()
    k_me = round(0.7 * k)
    leak = np.concatenate([rng.choice(np.flatnonzero(month_end), k_me, replace=False),
                           rng.choice(np.flatnonzero(~month_end), k - k_me, replace=False)])
    applied[leak] += rng.choice([5, 10], len(leak))
    e["discount_pct"], e["_approved_pct"] = applied, approved
    e["_leak"] = False
    e.loc[leak, "_leak"] = True
    e["net_price_inr"] = e["list_price_inr"] * (100 - e["discount_pct"]) // 100
    return e


def make_approvals(rng, e):
    a = e.loc[e["_approved_pct"] > 0, ["enrolment_id", "enrol_ts", "_approved_pct"]].copy()
    a["approved_at"] = a["enrol_ts"] - pd.to_timedelta(rng.integers(10, 48 * 60, len(a)), "min")
    a["approver_id"] = rng.choice([f"M{i:02d}" for i in range(1, 13)], len(a))
    a.insert(0, "approval_id", [f"A{i:07d}" for i in range(1, len(a) + 1)])
    return a.rename(columns={"_approved_pct": "approved_discount_pct"}).drop(columns="enrol_ts")


def refund_probability(e, teams):
    t = teams.set_index("team_id")
    team_eff = e["_team_id"].map(t["_team_eff"]).to_numpy()
    wave = e["_team_id"].map(t["_wave"]).to_numpy()
    g = np.select([wave == w for w in WAVE_START], [MONTHS.get_loc(pd.Period(WAVE_START[w])) for w in WAVE_START], -1)
    ev = e["_m"].to_numpy() - g                                       # months since go-live
    policy = np.where((g < 0) | (ev < 0), 0.0,
                      np.select([ev == 0, ev == 1], [-0.01, -0.02], -0.03))       # effect 2
    hp = np.where(e["_hp"], 2.5, 1.0)                                              # effect 1
    trend = 0.0004 * e["_m"].to_numpy()                                            # common drift
    return np.clip(hp * (0.07 + team_eff + trend) + policy, 0.005, 0.6)


def make_money(rng, e, teams):
    n = len(e)
    p30 = refund_probability(e, teams)
    r30 = rng.random(n) < p30
    later = ~r30 & (rng.random(n) < 0.015)
    rday = np.where(r30, rng.integers(1, 31, n), np.where(later, rng.integers(31, 121, n), 0))
    refund_ts = e["enrol_ts"] + pd.to_timedelta(rday, "D") + pd.to_timedelta(rng.integers(0, 600, n), "min")
    refund_ts = refund_ts.where((rday > 0) & (refund_ts < HORIZON))

    net, dp = e["net_price_inr"].to_numpy(), e["down_payment_pct"].to_numpy()
    first_amt = np.rint(net * dp).astype(int)
    pays = [pd.DataFrame({"enrolment_id": e["enrolment_id"], "instalment_no": 0, "amount_inr": first_amt,
                          "ts": e["enrol_ts"] + pd.to_timedelta(rng.integers(1, 30, n), "min"),
                          "channel": "gateway"})]
    # EMI: 12 instalments; effect 5 lives in the monthly default hazard.
    emi = e["payment_plan"].eq("emi").to_numpy()
    h = 0.02 * np.where(e["lead_source"].eq("paid_social"), 1.6, 1.0) * np.where(dp >= 0.3, 0.5, 1.0)
    default_at = rng.geometric(h)                        # learner stops paying from this instalment on
    rem = net - first_amt
    inst = rem // 12
    for k in range(1, 13):
        amt = np.where(k < 12, inst, rem - 11 * inst)
        keep = emi & (k < default_at)
        due = e["enrol_ts"] + pd.DateOffset(months=k)
        pays.append(pd.DataFrame({"enrolment_id": e["enrolment_id"][keep], "instalment_no": k,
                                  "amount_inr": amt[keep],
                                  "ts": (due + pd.to_timedelta(rng.integers(0, 4 * 1440, n), "min"))[keep],
                                  "channel": "gateway"}))
    # Loan partner disbursement: 7-20 days, but 1.1% arrive 30-45 days late (effect 4).
    loan = e["payment_plan"].eq("loan").to_numpy()
    late = loan & (rng.random(n) < 0.011)
    delay = np.where(late, rng.integers(30, 46, n), rng.integers(7, 21, n))
    pays.append(pd.DataFrame({"enrolment_id": e["enrolment_id"][loan], "instalment_no": 0,
                              "amount_inr": (net - first_amt)[loan],
                              "ts": (e["enrol_ts"] + pd.to_timedelta(delay, "D"))[loan],
                              "channel": "loan_partner"}))
    pay = pd.concat(pays, ignore_index=True)
    stop = pay["enrolment_id"].map(pd.Series(refund_ts.to_numpy(), index=e["enrolment_id"]))
    pay = pay[(pay["ts"] < HORIZON) & ~(pay["ts"] >= stop)].reset_index(drop=True)

    refunded = e.loc[refund_ts.notna(), ["enrolment_id"]].assign(refund_ts=refund_ts.dropna().to_numpy())
    paid = pay.groupby("enrolment_id")["amount_inr"].sum()
    refunded["amount_inr"] = refunded["enrolment_id"].map(paid).fillna(0).astype(int)
    refunded["reason_code"] = rng.choice(["changed_mind", "financial", "not_as_expected", "schedule"],
                                         len(refunded))
    refunded = refunded[refunded["amount_inr"] > 0].reset_index(drop=True)
    refunded.insert(0, "refund_id", [f"R{i:06d}" for i in range(1, len(refunded) + 1)])
    late_ids = e.loc[late, "enrolment_id"]
    return pay, refunded, set(late_ids[late_ids.isin(pay.loc[pay.channel == "loan_partner", "enrolment_id"])])