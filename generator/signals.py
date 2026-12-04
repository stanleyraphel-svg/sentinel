"""Day 3: the CRM and the voice of the learner (leads, calls, QA audits, NPS, tickets)."""
import numpy as np
import pandas as pd
from .entities import MONTHS, HORIZON, FIRST, LAST
from .money import SOURCES

NEUTRAL = ["Let me explain the curriculum structure.", "The program runs 11 months with weekend live classes.",
           "Aapka current role kya hai?", "There is a capstone project at the end.",
           "EMI options are available through our partners.", "The next batch starts on the 15th.",
           "You will get a dedicated mentor.", "Kya aap weekdays mein 2 ghante de paoge?"]
PROMISES = ["I guarantee you will get placed after this.", "This comes with 100% placement guarantee.",
            "You can take a full refund anytime, no questions.", "Guaranteed salary hike of 50 percent.",
            "Placement pakka hai sir, tension mat lo.", "Job guarantee hai is course mein.",
            "Refund kabhi bhi mil jayega, don't worry."]
TOPICS = {
    "placement": ["They promised 100% placement but no interviews till now.",
                  "placement ka promise kiya tha, ab koi call nahi aa raha",
                  "counsellor said job guarantee, which was not true",
                  "promised placement support, nothing happened after the course"],
    "support": ["support tickets take weeks to resolve", "no response from student support for 10 days",
                "support team reply hi nahi karta"],
    "content": ["course content is outdated and old", "videos are old, the tools used are outdated",
                "content purana hai, kuch naya nahi"],
    "refund": ["refund process is very slow and confusing", "asked for a refund, still pending after a month",
               "refund ke liye bahut follow up karna pada"],
    "price": ["fees are too high for what is offered", "too expensive compared to other courses",
              "itna paisa worth nahi hai"],
    "schedule": ["live class timings clash with my office hours", "weekend sessions are too long, cannot attend",
                 "class timing suit nahi karti, office ke saath clash"],
}
POSITIVE = ["Good content and helpful faculty", "Live classes are useful", "Mentor sessions accha hai",
            "Projects were practical", "Worth it so far", "", "", "Okay experience"]


def random_ts(rng, n, start="2024-01-01"):
    lo, hi = pd.Timestamp(start).value, HORIZON.value
    return pd.to_datetime(rng.integers(lo, hi, n)).floor("min")


def phone_variants(rng, digits):
    """Same number, four spellings. Silver must normalise them back to 10 digits."""
    fmt = rng.integers(0, 4, len(digits))
    d = pd.Series(digits)
    return np.select([fmt == 0, fmt == 1, fmt == 2],
                     [d, "+91-" + d, "+91 " + d.str[:5] + " " + d.str[5:]], "0" + d)


def make_leads(rng, sf, e):
    n = max(round(1_500_000 * sf), len(e) * 3)
    created = random_ts(rng, n).to_numpy().copy()
    conv = np.arange(len(e))                                   # the first len(e) leads convert
    created[conv] = (e["enrol_ts"] - pd.to_timedelta(rng.integers(3, 31, len(e)), "D")).to_numpy()
    src = rng.choice(SOURCES, n, p=[.3, .3, .25, .08, .07])
    src[conv] = e["lead_source"].to_numpy()
    digits = pd.Series(rng.integers(6_000_000_000, 9_999_999_999, n)).astype(str).to_numpy()
    first, last = rng.choice(FIRST, n), rng.choice(LAST, n)
    leads = pd.DataFrame({"created_ist": created, "name": pd.Series(first) + " " + last, "_digits": digits,
                          "email": (pd.Series(first) + "." + last).str.lower() + rng.integers(1, 999, n).astype(str)
                          + "@example.com", "source": src,
                          "utm_campaign": rng.choice(["brand", "always_on", "webinar_push", "retarget"], n)})
    leads["utm_content"] = rng.choice(["video_a", "video_b", "static_1", "carousel"], n)
    perm = rng.permutation(n)
    leads["lead_id"] = [f"L{i:08d}" for i in perm + 1]
    e = e.assign(lead_id=leads["lead_id"].to_numpy()[conv])
    # 7% duplicates: same person, new lead id, phone re-spelled, email upper-cased, a few hours later
    dup = leads.iloc[rng.choice(n, round(0.07 * n), replace=False)].copy()
    dup["created_ist"] = dup["created_ist"] + pd.to_timedelta(rng.integers(30, 600, len(dup)), "min")
    dup["email"] = np.where(rng.random(len(dup)) < .5, dup["email"].str.upper(), dup["email"])
    dup["lead_id"] = [f"L9{i:07d}" for i in range(len(dup))]
    leads = pd.concat([leads, dup], ignore_index=True)
    leads["phone"] = phone_variants(rng, leads["_digits"].to_numpy())
    leads = leads[leads["created_ist"] < HORIZON].sort_values("created_ist", ignore_index=True)
    return leads, e


def make_calls(rng, sf, leads, counsellors):
    n = round(3_000_000 * sf)
    calls = pd.DataFrame({"call_id": [f"K{i:09d}" for i in range(1, n + 1)],
                          "lead_id": rng.choice(leads["lead_id"], n),
                          "counsellor_id": rng.choice(counsellors["counsellor_id"], n).astype(object),
                          "call_start_utc": random_ts(rng, n) - pd.Timedelta(hours=5, minutes=30),
                          "duration_sec": np.rint(rng.lognormal(5.2, 0.9, n)).astype(int),
                          "disposition": rng.choice(["connected", "no_answer", "callback", "not_interested"],
                                                    n, p=[.45, .3, .15, .1])})
    calls.loc[rng.random(n) < 0.02, "counsellor_id"] = None    # 2% missing counsellor
    return calls


def make_audits(rng, sf, calls, counsellors):
    n = round(90_000 * sf)
    c = counsellors.set_index("counsellor_id")
    picked = calls[calls["counsellor_id"].notna()].sample(n, random_state=int(rng.integers(1e9)))
    hp = c.loc[picked["counsellor_id"], "_high_pressure"].to_numpy()
    promise = rng.random(n) < np.where(hp, 0.18, 0.03)                     # effect 1: x6 promises
    text = [" ".join(rng.choice(NEUTRAL, 2, replace=False)) + (" " + rng.choice(PROMISES) if p else "")
            for p in promise]
    scores = rng.integers(2, 6, (n, 4))
    return pd.DataFrame({"audit_id": [f"Q{i:07d}" for i in range(1, n + 1)],
                         "call_id": picked["call_id"].to_numpy(),
                         "counsellor_id": picked["counsellor_id"].to_numpy(),
                         "audited_at": (picked["call_start_utc"] + pd.Timedelta(hours=5, minutes=30)
                                        + pd.to_timedelta(rng.integers(1, 72, n), "h")).to_numpy(),
                         "score_opening": scores[:, 0], "score_needs": scores[:, 1],
                         "score_product": scores[:, 2], "score_compliance": np.where(promise, 1, scores[:, 3]),
                         "fatal_flag": np.where(promise, rng.random(n) < .7, rng.random(n) < .02),
                         "transcript_snippet": text})


def make_nps(rng, sf, e):
    pool = e[e["enrol_ts"] + pd.Timedelta(days=60) < HORIZON]
    n = min(round(35_000 * sf), len(pool))
    s = pool.sample(n, random_state=int(rng.integers(1e9)))
    hp = s["_hp"].to_numpy()
    u = rng.random(n)
    # Effect 1: NPS 20 vs 2 (gap -18): promoter/passive/detractor = .45/.30/.25 vs .38/.26/.36
    p_pro, p_pas = np.where(hp, .38, .45), np.where(hp, .26, .30)
    score = np.where(u < p_pro, rng.integers(9, 11, n),
                     np.where(u < p_pro + p_pas, rng.integers(7, 9, n), rng.integers(0, 7, n)))
    beta = {"content": .6, "faculty": .3, "support": .9, "career_services": 1.0, "value_for_money": .4}
    out = pd.DataFrame({"response_id": [f"N{i:07d}" for i in range(1, n + 1)],
                        "enrolment_id": s["enrolment_id"].to_numpy(),
                        "responded_at": (s["enrol_ts"] + pd.to_timedelta(rng.integers(30, 61, n), "D")).to_numpy(),
                        "nps_score": score})
    for k, b in beta.items():
        out[f"rate_{k}"] = np.clip(np.rint(3 + b * (score - 6) / 2 + rng.normal(0, .8, n)), 1, 5).astype(int)
    detr = score <= 6
    # Effect 6: "placement" is 22% of detractor complaints for high-pressure learners, 3% otherwise
    topic = np.where(rng.random(n) < np.where(hp, .22, .03), "placement",
                     rng.choice([t for t in TOPICS if t != "placement"], n))
    verb = [rng.choice(TOPICS[t]) if d else rng.choice(POSITIVE) for t, d in zip(topic, detr)]
    blank = rng.random(n) < .15
    out["verbatim"] = np.where(blank, "", verb)
    out["_topic"] = np.where(detr & ~blank, topic, "")
    out["_hp"] = hp
    return out


def make_tickets(rng, sf, e):
    n = round(70_000 * sf)
    s = e.sample(n, replace=True, random_state=int(rng.integers(1e9)))
    cat = rng.choice(["Refund", "refund ", "REFUND req", "Tech issue", "tech-issue", "Payment", "Content",
                      "Certificate", "Placement"], n)
    return pd.DataFrame({"ticket_id": [f"S{i:07d}" for i in range(1, n + 1)],
                         "enrolment_id": s["enrolment_id"].to_numpy(),
                         "created_at": (s["enrol_ts"] + pd.to_timedelta(rng.integers(1, 200, n), "D")).to_numpy(),
                         "category": cat, "resolution_hours": np.rint(rng.gamma(2, 20, n)).astype(int),
                         "csat": rng.integers(1, 6, n)}).query("created_at < @HORIZON")