"""Day 3: make it messy, write the raw files, seal the answer key."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from .entities import (MONTHS, WAVE_START, make_teams, make_counsellors, counsellor_snapshots,
                       make_programs, policy_rollout)
from .money import make_enrolments, make_approvals, make_money
from .signals import make_leads, make_calls, make_audits, make_nps, make_tickets

IST_FMT = "%d/%m/%Y %H:%M"            # how the CRM exports time: IST, day first
DRIFT_DATE = pd.Timestamp("2025-03-01")


def public(df):
    """Drop hidden truth columns before anything touches disk."""
    return df[[c for c in df.columns if not c.startswith("_")]]


def gateway_records(rng, pay):
    g = pay[pay["channel"] == "gateway"].reset_index(drop=True)
    g.insert(0, "txn_id", [f"G{i:09d}" for i in range(1, len(g) + 1)])
    dup = g.iloc[rng.choice(len(g), round(0.004 * len(g)), replace=False)].copy()        # effect 4
    dup["ts"] = dup["ts"] + pd.to_timedelta(rng.integers(30, 111, len(dup)), "s")
    dup["txn_id"] = [f"G8{i:08d}" for i in range(len(dup))]
    orphan = g.sample(round(0.003 * len(g)), random_state=int(rng.integers(1e9))).copy()
    orphan["enrolment_id"] = [f"E9{i:06d}" for i in range(len(orphan))]                  # no such enrolment
    orphan["txn_id"] = [f"G7{i:08d}" for i in range(len(orphan))]
    g = pd.concat([g, dup, orphan], ignore_index=True).sort_values("ts", ignore_index=True)
    g["captured_at"] = (g["ts"] - pd.Timedelta(hours=5, minutes=30)).dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    g["method"] = rng.choice(["upi", "card", "netbanking"], len(g))
    return g, list(dup["txn_id"]), list(orphan["txn_id"])


def write_jsonl(df, path, drift=False):
    with open(path, "w") as f:
        for r in df.to_dict("records"):
            rec = {k: r[k] for k in ("txn_id", "enrolment_id", "instalment_no", "captured_at", "method")}
            if drift and r["ts"] >= DRIFT_DATE:
                rec["amount_paise"] = int(r["amount_inr"]) * 100       # schema drift: field AND unit change
            else:
                rec["amt"] = int(r["amount_inr"])
            f.write(json.dumps(rec) + "\n")


def build_world(sf, seed, out):
    rng = np.random.default_rng(seed)
    raw, key = Path(out) / "raw", Path(out) / "answer_key"
    for sub in ["leads", "counsellors", "payments", "ref", "crm", "voice"]:
        (raw / sub).mkdir(parents=True, exist_ok=True)
    key.mkdir(parents=True, exist_ok=True)

    teams = make_teams(rng)
    counsellors = make_counsellors(rng, teams)
    programs = make_programs(rng)
    e = make_enrolments(rng, sf, counsellors, programs)
    approvals = make_approvals(rng, e)
    pay, refunds, late_ids = make_money(rng, e, teams)
    leads, e = make_leads(rng, sf, e)
    calls = make_calls(rng, sf, leads, counsellors)
    audits = make_audits(rng, sf, calls, counsellors)
    nps = make_nps(rng, sf, e)
    tickets = make_tickets(rng, sf, e)

    # --- reference data
    public(teams).to_csv(raw / "ref/teams.csv", index=False)
    programs.to_csv(raw / "ref/program_prices.csv", index=False)
    policy_rollout(teams).to_csv(raw / "ref/policy_rollout.csv", index=False)
    snaps = counsellor_snapshots(counsellors)
    for m, s in snaps.groupby("snapshot_month"):
        s.to_csv(raw / f"counsellors/counsellors_{m}.csv", index=False)

    # --- CRM: monthly lead drops, IST strings, utm_content only from Jul 2025
    leads["created_ist_str"] = leads["created_ist"].dt.strftime(IST_FMT)
    cols = ["lead_id", "created_ist_str", "name", "phone", "email", "source", "utm_campaign"]
    for m, s in leads.groupby(leads["created_ist"].dt.to_period("M")):
        c = cols + (["utm_content"] if m >= pd.Period("2025-07") else [])
        s[c].rename(columns={"created_ist_str": "created_ist"}).to_csv(raw / f"leads/leads_{m}.csv", index=False)
    enrol = public(e).assign(enrol_ist=e["enrol_ts"].dt.strftime(IST_FMT))
    enrol[["enrolment_id", "lead_id", "counsellor_id", "program_id", "enrol_ist", "payment_plan",
           "down_payment_pct", "discount_pct", "net_price_inr"]].to_csv(raw / "crm/enrolments.csv", index=False)
    approvals.to_csv(raw / "crm/discount_approvals.csv", index=False)
    calls.to_parquet(raw / "crm/calls.parquet", index=False)

    # --- money
    g, dup_txn, orphan_txn = gateway_records(rng, pay)
    for m, s in g.groupby(g["ts"].dt.to_period("M")):
        write_jsonl(s, raw / f"payments/gateway_{m}.jsonl", drift=True)
    loans = pay[pay["channel"] == "loan_partner"].reset_index(drop=True)
    pd.DataFrame({"loan_ref": [f"LN{i:07d}" for i in range(1, len(loans) + 1)],
                  "enrolment_id": loans["enrolment_id"], "disbursed_on": loans["ts"].dt.strftime("%Y-%m-%d"),
                  "amount_inr": loans["amount_inr"]}).to_csv(raw / "payments/loan_disbursements.csv", index=False)
    ok = refunds[refunds["refund_ts"] < pd.Timestamp("2026-06-25")]
    dref = ok.iloc[rng.choice(len(ok), max(1, round(0.006 * len(refunds))), replace=False)].copy()   # effect 4
    dref["refund_ts"] = dref["refund_ts"] + pd.to_timedelta(rng.integers(1, 6, len(dref)), "D")
    dref["refund_id"] = [f"R9{i:05d}" for i in range(len(dref))]
    allref = pd.concat([refunds, dref], ignore_index=True).sort_values("refund_ts")
    allref.assign(refund_date=allref["refund_ts"].dt.strftime("%d-%m-%Y"))[
        ["refund_id", "enrolment_id", "refund_date", "amount_inr", "reason_code"]].to_csv(
        raw / "payments/refunds.csv", index=False)

    # --- voice of the learner
    audits.assign(audited_at=audits["audited_at"].dt.strftime("%Y-%m-%d %H:%M")).to_json(
        raw / "voice/call_audits.jsonl", orient="records", lines=True)
    public(nps).assign(responded_at=nps["responded_at"].dt.strftime("%Y-%m-%d")).to_csv(
        raw / "voice/nps_responses.csv", index=False)
    tickets.assign(created_at=tickets["created_at"].dt.strftime("%Y-%m-%d %H:%M")).to_json(
        raw / "voice/tickets.jsonl", orient="records", lines=True)

    # --- the answer key: only the validation suite may read this file
    leak = e[e["_leak"]]
    truth = {
        "sf": sf, "seed": seed,
        "e1_high_pressure": sorted(counsellors.loc[counsellors["_high_pressure"], "counsellor_id"]),
        "e1_refund_risk_ratio": 2.5, "e1_promise_rate": {"base": 0.03, "high_pressure": 0.18},
        "e1_nps_gap": -18,
        "e2_policy": {"waves": {t: WAVE_START[w] for t, w in zip(teams["team_id"], teams["_wave"]) if w},
                      "effect_pp_by_month": {"0": -1.0, "1": -2.0, "2+": -3.0}, "long_run_att_pp": -3.0},
        "e3_discount_leak": {"enrolment_ids": sorted(leak["enrolment_id"]), "count": int(len(leak)),
                             "value_inr": int((leak["list_price_inr"] * (leak["discount_pct"] - leak["_approved_pct"])
                                               // 100).sum())},
        "e4_payment_errors": {"duplicate_capture_txn_ids": sorted(dup_txn), "orphan_txn_ids": sorted(orphan_txn),
                              "duplicate_refund_ids": sorted(dref["refund_id"]),
                              "late_disbursement_enrolment_ids": sorted(late_ids)},
        "e5_emi_default": {"base_monthly_hazard": 0.02, "hr_paid_social": 1.6, "hr_down_ge_30pct": 0.5},
        "e6_placement_topic": {"share_high_pressure": 0.22, "share_other": 0.03},
        "e7_calendar": {"month_end_weight": 2.69, "festive_months": [10, 11],
                        "price_rise_programs": sorted(programs.loc[programs["valid_from"] == "2026-01-01", "program_id"]),
                        "price_rise_pct": 12},
        "e8_tenure_effect": 0.0,
    }
    (key / "ground_truth.json").write_text(json.dumps(truth, indent=2))
    return truth