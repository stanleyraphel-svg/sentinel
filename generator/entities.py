"""Day 1: the slow-moving entities of the simulated world.

Columns that start with "_" are hidden truth. They drive the simulation but are
never written to the raw files; only answer_key/ground_truth.json records them.
"""
import numpy as np
import pandas as pd

MONTHS = pd.period_range("2024-01", "2026-06", freq="M")      # 30 months
HORIZON = pd.Timestamp("2026-07-01")                           # nothing happens on or after this
WAVE_START = {1: "2025-04", 2: "2025-08", 3: "2025-12"}       # staggered script rollout
BUS = ["BU-North", "BU-South", "BU-East", "BU-West"]
FIRST = ["Aarav", "Vivaan", "Aditya", "Ishaan", "Kabir", "Rohan", "Arjun", "Sai", "Ananya", "Diya",
         "Isha", "Meera", "Kavya", "Riya", "Sneha", "Pooja", "Rahul", "Neha", "Vikram", "Priya"]
LAST = ["Sharma", "Patel", "Iyer", "Reddy", "Nair", "Gupta", "Shah", "Das", "Rao", "Mehta",
        "Joshi", "Kulkarni", "Singh", "Khan", "Bose", "Pillai"]
FIELDS = ["Data Science", "Product Management", "Digital Marketing", "Cloud Computing",
          "Finance", "HR Analytics", "UX Design", "Cybersecurity"]
LEVELS = {"Certificate": (80, 150), "Advanced Certificate": (150, 250), "PG Diploma": (250, 450)}


def make_teams(rng):
    teams = pd.DataFrame({"team_id": [f"T{i:02d}" for i in range(1, 25)],
                          "bu": np.repeat(BUS, 6)})
    teams["team_name"] = "Team " + teams["team_id"].str[1:]
    # Hidden: each team's refund LEVEL. Teams differ in level, never in trend.
    teams["_team_eff"] = rng.normal(0, 0.015, len(teams))
    # Wave 1 goes to the 6 worst teams (selection on levels); waves 2-3 are random; 6 never treated.
    order = teams["_team_eff"].sort_values(ascending=False).index.to_numpy()
    rest = rng.permutation(order[6:])
    wave = np.zeros(len(teams), dtype=int)
    wave[order[:6]], wave[rest[:6]], wave[rest[6:12]] = 1, 2, 3
    teams["_wave"] = wave
    return teams


def make_counsellors(rng, teams, n=180, n_high_pressure=12):
    c = pd.DataFrame({"counsellor_id": [f"C{i:03d}" for i in range(1, n + 1)]})
    c["name"] = rng.choice(FIRST, n) + " " + rng.choice(LAST, n)
    c["team_id"] = rng.permutation(np.resize(teams["team_id"].to_numpy(), n))
    eff = c["team_id"].map(teams.set_index("team_id")["_team_eff"])
    # Effect 8 (planted zero): tenure is lower in high-refund teams but causes nothing.
    c["tenure_months_2024_01"] = np.clip(24 - 700 * eff + rng.normal(0, 8, n), 1, 84).round().astype(int)
    c["_high_pressure"] = False
    c.loc[rng.choice(n, n_high_pressure, replace=False), "_high_pressure"] = True   # effect 1
    # About 20% move once, to another team in the same BU, on the 1st of a month.
    c["_move_idx"] = np.where(rng.random(n) < 0.20, rng.integers(3, 28, n), -1)
    bu_of = teams.set_index("team_id")["bu"]
    teams_in = {b: teams.loc[teams["bu"] == b, "team_id"].tolist() for b in BUS}
    c["_new_team"] = [rng.choice([t for t in teams_in[bu_of[cur]] if t != cur]) if m >= 0 else cur
                      for cur, m in zip(c["team_id"], c["_move_idx"])]
    return c


def team_at(counsellors, counsellor_ids, month_idx):
    """Team of each counsellor in a given month index (the truth the SCD2 must rebuild)."""
    cc = counsellors.set_index("counsellor_id").loc[counsellor_ids]
    moved = (cc["_move_idx"].to_numpy() >= 0) & (np.asarray(month_idx) >= cc["_move_idx"].to_numpy())
    return np.where(moved, cc["_new_team"].to_numpy(), cc["team_id"].to_numpy())


def counsellor_snapshots(c):
    """One row per counsellor per month, the way an HR export arrives."""
    snaps = []
    for i, m in enumerate(MONTHS):
        s = c[["counsellor_id", "name"]].copy()
        s["team_id"] = team_at(c, c["counsellor_id"], np.full(len(c), i))
        s["tenure_months"] = c["tenure_months_2024_01"] + i
        s["snapshot_month"] = str(m)
        snaps.append(s)
    return pd.concat(snaps, ignore_index=True)


def make_programs(rng):
    rows = [{"program_name": f"{lvl} in {f}", "level": lvl,
             "list_price_inr": int(rng.integers(lo, hi + 1)) * 1000}
            for f in FIELDS for lvl, (lo, hi) in LEVELS.items()]
    p = pd.DataFrame(rows)
    p.insert(0, "program_id", [f"P{i:02d}" for i in range(1, len(p) + 1)])
    p["valid_from"] = "2024-01-01"
    # Effect 7c: +12% list price on 6 programs from 1 Jan 2026, kept on a ₹1,000 grid.
    rise = p.iloc[rng.choice(len(p), 6, replace=False)].copy()
    rise["list_price_inr"] = (rise["list_price_inr"] * 1.12 / 1000).round().astype(int) * 1000
    rise["valid_from"] = "2026-01-01"
    return pd.concat([p, rise], ignore_index=True)


def policy_rollout(teams):
    t = teams[teams["_wave"] > 0]
    return pd.DataFrame({"team_id": t["team_id"].to_numpy(),
                         "go_live_date": [WAVE_START[w] + "-01" for w in t["_wave"]]})