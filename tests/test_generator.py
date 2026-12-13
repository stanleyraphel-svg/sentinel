"""Day 3 gate: the generator is fast, deterministic, and never leaks hidden truth."""
import glob
import hashlib
import pathlib
import time

import pandas as pd
import pytest

from generator.write import build_world


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    out = tmp_path_factory.mktemp("w")
    t0 = time.time()
    truth = build_world(0.01, 42, out)
    return out, truth, time.time() - t0


def digest(folder):
    h = hashlib.sha256()
    for f in sorted(glob.glob(f"{folder}/raw/**/*.*", recursive=True)):
        h.update(pathlib.Path(f).read_bytes())
    return h.hexdigest()


def test_fast(world):
    assert world[2] < 60


def test_deterministic(world, tmp_path):
    build_world(0.01, 42, tmp_path)
    assert digest(world[0]) == digest(tmp_path)


def test_no_hidden_columns_on_disk(world):
    for f in glob.glob(f"{world[0]}/raw/**/*.csv", recursive=True):
        assert not [c for c in pd.read_csv(f, nrows=1).columns if c.startswith("_")], f


def test_referential_integrity(world):
    raw = f"{world[0]}/raw"
    e = pd.read_csv(f"{raw}/crm/enrolments.csv")
    c = pd.concat(pd.read_csv(f) for f in glob.glob(f"{raw}/counsellors/*.csv"))
    assert e["counsellor_id"].isin(c["counsellor_id"]).all()
    assert e["enrolment_id"].is_unique


def test_money_is_integer_rupees(world):
    r = pd.read_csv(f"{world[0]}/raw/payments/refunds.csv")
    assert (r["amount_inr"] > 0).all() and r["amount_inr"].dtype.kind == "i"


def test_answer_key_matches_design(world):
    truth = world[1]
    n = len(pd.read_csv(f"{world[0]}/raw/crm/enrolments.csv"))
    assert truth["e3_discount_leak"]["count"] == round(0.03 * n)
    assert len(truth["e1_high_pressure"]) == 12
    assert len(truth["e2_policy"]["waves"]) == 18


def test_analysis_code_never_reads_the_answer_key():
    for pattern in ["src/**/*.py", "scripts/**/*.py", "sentinel_dbt/**/*.py", "sentinel_dbt/**/*.sql"]:
        for f in glob.glob(pattern, recursive=True):
            p = pathlib.Path(f)
            if not p.is_file() or "target" in p.parts or "dbt_packages" in p.parts:
                continue                       # skip folders and dbt's generated output
            assert "ground_truth" not in p.read_text(), f