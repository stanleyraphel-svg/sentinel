"""The methods regression suite: every module must recover its planted effect.
Runs at SF 1, seed 42. Only this file may read the answer key."""
import json
import os
import pathlib

import numpy as np
import pytest

from sentinel import m1_leakage, m2_risk, m3_causal, m4_survival, m5_voc, m6_forecast

DATA = os.environ.get("SENTINEL_DATA", "data")


@pytest.fixture(scope="session")
def truth():
    return json.loads(pathlib.Path(f"{DATA}/answer_key/ground_truth.json").read_text())


@pytest.fixture(scope="session")
def gold():
    from sentinel.io import load_gold
    return load_gold()


def test_e1_high_pressure_precision(gold, truth):
    r = m2_risk.counsellor_risk(gold["fact_enrolment"], gold["fact_audit"], gold["fact_nps"])
    assert len(set(r.index[:12]) & set(truth["e1_high_pressure"])) / 12 >= 0.75


def test_e2_policy_effect_inside_ci(gold, truth):
    p = m3_causal.team_month_panel(gold["fact_enrolment"], gold["dim_team"])
    _, lo, hi = m3_causal.att_long_run(p)
    assert lo <= truth["e2_policy"]["long_run_att_pp"] <= hi
    _, pre_lo, pre_hi = m3_causal.pretrend_average(p)
    assert pre_lo <= 0 <= pre_hi, "pre-trends are not flat"


def test_e3_discount_leak_exact(gold, truth):
    ex = m1_leakage.exceptions(gold["fact_enrolment"], gold["fact_payment"], gold["fact_refund"])
    leak = ex["unapproved_discount"]
    assert set(leak["enrolment_id"]) == set(truth["e3_discount_leak"]["enrolment_ids"])
    assert leak["unapproved_discount_inr"].sum() == truth["e3_discount_leak"]["value_inr"]


def test_e4_payment_errors_exact(gold, truth):
    ex = m1_leakage.exceptions(gold["fact_enrolment"], gold["fact_payment"], gold["fact_refund"])
    t = truth["e4_payment_errors"]
    assert set(ex["duplicate_capture"]["payment_id"]) == set(t["duplicate_capture_txn_ids"])
    assert set(ex["duplicate_refund"]["refund_id"]) == set(t["duplicate_refund_ids"])
    assert set(ex["late_disbursement"]["enrolment_id"]) == set(t["late_disbursement_enrolment_ids"])


def test_waterfall_closes(gold):
    _, gap = m1_leakage.waterfall(gold["fact_enrolment"], gold["fact_payment"], gold["fact_refund"],
                                  gold["fact_schedule"])
    assert gap == 0


def test_e5_hazard_ratios_inside_ci(gold, truth):
    from lifelines import CoxPHFitter
    d = m4_survival.emi_survival_table(gold["fact_enrolment"], gold["fact_payment"], gold["fact_schedule"])
    cph = CoxPHFitter().fit(d[["T", "E", "paid_social", "down_ge_30"]], "T", "E")
    ci = np.exp(cph.confidence_intervals_)
    assert ci.loc["paid_social"].iloc[0] <= truth["e5_emi_default"]["hr_paid_social"] <= ci.loc["paid_social"].iloc[1]
    assert ci.loc["down_ge_30"].iloc[0] <= truth["e5_emi_default"]["hr_down_ge_30pct"] <= ci.loc["down_ge_30"].iloc[1]


def test_e6_placement_topic_lift(gold, truth):
    n = gold["fact_nps"].merge(gold["fact_enrolment"][["enrolment_id", "counsellor_id"]], on="enrolment_id")
    det = n[(n["nps_score"] <= 6) & (n["verbatim"].str.len() > 0)].reset_index(drop=True)
    assign, top = m5_voc.topics(det["verbatim"])
    ids = m5_voc.components_for(top, ["placement", "guarantee", "promised", "promise", "interviews", "job"])
    *_, lift = m5_voc.topic_lift(assign, det["counsellor_id"].isin(truth["e1_high_pressure"]), ids)
    assert ids and lift >= 5


def test_e7_forecast_beats_naive(gold):
    bt = m6_forecast.backtest(m6_forecast.weekly_collections(gold["fact_payment"]))
    assert bt["mase_model"].mean() < 1 < bt["mase_naive"].mean()
    assert 0.70 <= bt["coverage_80"].mean() <= 0.90


def test_e8_tenure_is_a_planted_zero(gold):
    res = m2_risk.tenure_effect(gold["fact_enrolment"])
    _, _, lo, hi = res["within_team_month"]
    assert lo <= 0 <= hi
