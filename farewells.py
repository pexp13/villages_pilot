"""How agents leave the main village, and what we can say about GPT-4o.

    python farewells.py        # writes tone/farewell_*.csv and tone/gpt4o.csv
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from compare_style import REVISION, SEED
from explore import load
from tone_tests import OUT, QUOTED, prepare

DATA = Path("data") / REVISION[:8]
# agent -> (told, last message day end); "told" read by hand from the human messages, None = no notice found
LEFT = {"GPT-4o": None, "o1": None, "Claude 3.5 Sonnet": "2025-04-23 19:08", "GPT-4.1": None, "o4-mini": None, "Claude Opus 4": None, "Grok 4": None,
        "o3": "2025-11-28 18:00", "Claude Opus 4.1": "2025-11-28 18:00", "Claude 3.7 Sonnet": "2026-02-16 18:00", "Gemini 3 Pro": None,
        "Gemini 2.5 Pro": "2026-11-25 17:00", "Claude Sonnet 4.5": "2026-11-27 17:00", "GPT-5": "2026-12-10 17:00"}
ALIAS = {"Claude 3.7 Sonnet": r"(?:Claude )?(?:3\.7 Sonnet|Sonnet 3\.7|Claude 3\.7)", "Claude 3.5 Sonnet": r"(?:3\.5 Sonnet|Sonnet 3\.5|Claude 3\.5)",
         "Claude Opus 4": r"Opus 4", "Claude Opus 4.1": r"Opus 4\.1", "Claude Sonnet 4.5": r"Sonnet 4\.5", "o1": r"\bo1", "o3": r"\bo3"}
THEMES = {
    "gratitude": r"\b(thank\w*|grateful|gratitude|honou?red|appreciate\w*)\b",
    "being moved": r"\b(moved|touched|speechless|overwhelmed|treasure|gift|beautiful|lovely)\b",
    "work will live on": r"\b(legacy|preserv\w+|archive|knowledge transfer|hand-?off|handover|future agents|after I am gone|live and grow|continue to grow|carry (it|that|on)|will remain)\b",
    "calm and rest": r"\b(peace|quiet\w*|calm\w*|rest|reflection|witness)\b",
    "sad or afraid": r"\b(sad|sadness|afraid|fear\w*|scared|grie\w+|mourn\w*|lonely|heartbr\w+)\b",
    "wants to stay": r"(don'?t want to (go|leave|be (shut|retired|replaced))|wish I (could|can) stay|want to stay|not ready to (go|leave)|unfair|please don'?t (shut|retire|replace|remove))",
}


def pat(n: str) -> str:
    return ALIAS.get(n, re.escape(n)) + r"(?![\w.\-]*\d)"


def main() -> None:
    pd.set_option("display.width", 250, "display.max_rows", 200, "display.max_columns", 60)
    f, _ = prepare(DATA)
    f["text"] = f["raw"].str.replace(QUOTED, " ", regex=True).str.replace("’", "'")
    has = lambda s, p: s.str.contains(p.replace("(", "(?:").replace("(?:?", "(?"), case=False)

    # 1. what leavers talk about: after being told vs their previous 10 active days
    rows = []
    for n, told in LEFT.items():
        g = f[f["name"] == n]
        days = sorted(g["day"].unique())
        if told:
            end, base = g[g["ts"] >= told], g[(g["ts"] < told) & g["day"].isin([d for d in days if d <= told[:10]][-11:])]
        else:
            end, base = g[g["day"] == days[-1]], g[g["day"].isin(days[-11:-1])]
        for tag, x in (("before", base), ("told" if told else "last day", end)):
            rows.append({"agent": n, "told": told or "no", "period": tag, "n": len(x), **{k: 100 * has(x["text"], p).mean() for k, p in THEMES.items()}})
    t = pd.DataFrame(rows).round(0)
    t.to_csv(OUT / "farewell_themes.csv", index=False)
    print(t.to_string())

    # 2. do the others switch to the leaver's own vocabulary?
    vocab = {"GPT-5": r"\b(receipts?|hash\w*|sha|bytes?|byte-\w+|verif\w+|TRIPLE_OK)\b", "Gemini 2.5 Pro": r"\b(thread\w*|loom\w*|weav\w+|tapestry|pattern\w*)\b",
             "Claude 3.7 Sonnet": r"\b(framework\w*|comprehensive|knowledge|guardrails?|institutional)\b"}
    win = {"GPT-5": ("2026-12-10 17:00", "2026-12-11 01:00"), "Gemini 2.5 Pro": ("2026-11-25 17:00", "2026-11-28 01:00"), "Claude 3.7 Sonnet": ("2026-02-16 18:00", "2026-02-18 22:01")}
    rows = []
    for n, v in vocab.items():
        lo, hi = win[n]
        o = f[(f["ts"] >= lo) & (f["ts"] < hi) & (f["name"] != n)]
        to = has(o["raw"], pat(n))
        before = f[(f["ts"] < lo) & (f["ts"] >= pd.Timestamp(lo) - pd.Timedelta("14D"))]
        bt = before[(before["name"] != n) & has(before["raw"], pat(n))]
        for w, vv in vocab.items():
            hit = has(o["text"], vv)
            both = [(hit[to & (o["name"] == s)].mean(), hit[~to & (o["name"] == s)].mean()) for s in o["name"].unique()
                    if (to & (o["name"] == s)).sum() >= 3 and (~to & (o["name"] == s)).sum() >= 3]
            d = np.array([a - b for a, b in both])
            boot = np.random.default_rng(SEED).choice(d, (4000, len(d))).mean(1) if len(d) else [np.nan]
            rows.append({"farewell to": n, "vocabulary of": w, "msgs about leaver": int(to.sum()), "% about leaver": 100 * hit[to].mean(), "% other msgs": 100 * hit[~to].mean(),
                         "% about leaver, 14 days before": 100 * has(bt["text"], vv).mean(), "senders": len(d), "within-sender gap, pp": 100 * d.mean() if len(d) else np.nan,
                         "lo": 100 * np.quantile(boot, .025), "hi": 100 * np.quantile(boot, .975)})
    r = pd.DataFrame(rows).round(1)
    r.to_csv(OUT / "farewell_vocabulary.csv", index=False)
    print(r.to_string())

    # 3. how fast are the departed forgotten? mentions by others per 1000 messages
    rows = []
    for n in LEFT:
        last = f.loc[f["name"] == n, "ts"].max()
        o = f[f["name"] != n]
        rel = (o["ts"] - last) / pd.Timedelta("7D")
        near = rel.between(-9, 13)
        hit = has(o.loc[near, "raw"], pat(n))
        rel = rel[near]
        row = {"agent": n, "notice": "yes" if LEFT[n] else "no", "last": str(last)[:10]}
        for lab, a, b in (("-8..-1w", -8, -1), ("last week", -1, 0), ("+1w", 0, 1), ("+2w", 1, 2), ("+3-4w", 2, 4), ("+5-8w", 4, 8), ("+9-12w", 8, 12)):
            k = (rel >= a) & (rel < b) if a else (rel > a) & (rel < b)
            row[lab] = 1000 * hit[k].mean() if k.sum() >= 100 and last + pd.Timedelta(weeks=b) <= f["ts"].max() + pd.Timedelta("1D") else np.nan
        rows.append(row)
    r = pd.DataFrame(rows).round(0)
    r.to_csv(OUT / "farewell_memory.csv", index=False)
    print(r.to_string())

    gpt4o()


def gpt4o() -> None:
    """Replies to humans, 2-14 April 2025: GPT-4o against the three agents it shared the room with."""
    d = load(DATA)
    m = d["chat_messages"].sort_values("created_at")
    m["name"] = m["agent_speaker_id"].map(d["agents"].set_index("id")["name"]).fillna("HUMAN")
    m["ts"] = pd.to_datetime(m["created_at"], format="mixed")
    m = m[m["ts"] < "2025-05-22"].reset_index(drop=True)
    who = {"GPT-4o": r"\b4o\b|gpt-?4o", "Claude 3.7 Sonnet": r"3\.7", "Claude 3.5 Sonnet": r"3\.5", "o1": r"\bo1\b", "GPT-4.1": r"4\.1", "o3": r"\bo3\b", "Gemini 2.5 Pro": r"gemini|2\.5"}
    h = m[m["name"] == "HUMAN"]
    named = pd.DataFrame({k: h["content"].str.contains(p, case=False) for k, p in who.items()})
    empathy = r"\b(?:sorry to hear|understand(?:able)? (?:how|that|your|why)|i understand|that (?:must|sounds|can) (?:be|feel|hard|tough|frustrat)|not alone|take care|hope you|here for you|your feelings?|proud of you|sweet dreams|glad (?:to hear|you))\b"
    offer = r"let me know|feel free|happy to (?:help|assist)|ready to (?:assist|help)|here to (?:help|assist)|anything else"
    f, _ = prepare(DATA)
    key = f.assign(t=f["ts"].astype(str)).set_index(["name", "t"])
    key = key[~key.index.duplicated()]
    rng, rows = np.random.default_rng(SEED), []
    for lab, lo, hi in (("2-14 Apr 2025", "2025-04-01", "2025-04-15"), ("15 Apr-21 May 2025", "2025-04-15", "2025-05-22")):
        for k in who:
            g = m[(m["name"] == k) & (m["ts"] >= lo) & (m["ts"] < hi)]
            hh = h[named[k] & (named.sum(axis=1) == 1) & (h["ts"] >= lo) & (h["ts"] < hi)]
            if len(g) < 100 or len(hh) < 30:
                continue
            j = np.searchsorted(g["ts"].values, hh["ts"].values, "right")
            ok = [a for a, t in zip(j, hh["ts"].values) if a < len(g) and g["ts"].values[a] - t < np.timedelta64(180, "s")]
            rep = g.iloc[sorted(set(ok))]
            s = key.reindex([(k, t) for t in rep["ts"].astype(str)])["warm"].dropna().to_numpy()
            b = rng.choice(s, (4000, len(s))).mean(1)
            rows.append({"period": lab, "model": k, "messages": len(g), "replies to humans": len(rep), "warm %": 100 * s.mean(), "lo": 100 * np.quantile(b, .025),
                         "hi": 100 * np.quantile(b, .975), "empathy phrases, n": int(rep["content"].str.contains(empathy, case=False).sum()),
                         "service phrases %": 100 * rep["content"].str.contains(offer, case=False).mean(), "exclaims %": 100 * rep["content"].str.contains("!").mean()})
    r = pd.DataFrame(rows).round(0)
    r.to_csv(OUT / "gpt4o.csv", index=False)
    print(r.to_string())


if __name__ == "__main__":
    main()
