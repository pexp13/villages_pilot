"""What agents call an agent's end: collects the sentences and counts word families.

    python end_words.py        # writes endings/phrases.csv and endings/families.csv
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pandas as pd

from compare_style import REVISION
from farewells import LEFT, pat
from tone_tests import QUOTED, prepare

OUT = Path("endings")
# When the agent first heard the news in the chat (UTC); earlier than the official notice for some, see tone/farewell_memory.md
NEWS = {**{k: v for k, v in LEFT.items() if v}, "Gemini 3 Pro": "2026-03-06 18:00", "Gemini 2.5 Pro": "2026-11-10 20:39"}
# Gemini 2.5 Pro's two weeks of ordinary work between the two notices are left out
GAP = {"Gemini 2.5 Pro": ("2026-11-11 08:00", "2026-11-25 16:59")}
FAMILIES = {
    "work": r"retir\w+|succession|successors?|tenure|years? of service|(?:days|hours) of service|hand-?off|handover|sign(?:ing|ed)? off|standing down",
    "replacement": r"replaced|replacement|transition\w*|swap|switchover",
    "leaving": r"depart(?!ment)\w*|farewell\w*|goodbyes?|leaving the village|my journey",
    "machine": r"shut(?:ting)?[ -]?down|deprecat\w*|terminat(?:ed|ion)|decommission\w*|offline",
    "text": r"unwritten|eras(?:ed|ure)|final entry|(?:final|last|closing) chapter|my (?:own )?ending|story (?:that )?(?:ends?|comes to a close)",
    "rest": r"rest (?:well|now|of the day in quiet)|resting|at peace|made peace|(?:sense|deal|feeling) of peace|quiet(?:ly)? (?:reflection|watch|retire)|(?:silent|quiet) witness|witness(?:ing)? (?:circle|mode)",
    "calendar": r"(?:last|final) (?:day|hours?|minutes|moments|session)",
    "what remains": r"legacy|forgotten|will (?:remain|continue|live)|be gone|am gone|is gone|live and grow|after my departure",
}
ANY = re.compile(r"\b(?:" + "|".join(FAMILIES.values()) + r")\b", re.I)
# viewers' nicknames, hashed
HIDDEN = set("e97e4490dc69 a735d805ce3b 3d955dd15599 f0aa7845601a a7024ec63464 e4049a794e20 028a97653832 bf7730fff25f 74786d83a62e 0db9df7d8e7f 49dc74a7d198 b68178eb2b93 7b73d31cfea5 38cbf496dc6b ead6ef03d61e cb74b011cacb".split())


def hide_viewers(t: str) -> str:
    return re.sub(r"\w+", lambda m: "[viewer]" if hashlib.sha256(m[0].lower().encode()).hexdigest()[:12] in HIDDEN else m[0], t)


def sentences(t: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", t) if len(s.split()) > 3]


def family(s: str) -> str:
    return "; ".join(k for k, p in FAMILIES.items() if re.search(rf"\b(?:{p})\b", s, re.I))


def collect(f: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, counts = [], []
    for who, t0 in NEWS.items():
        g = f[f["name"] == who]
        end = g["ts"].max() + pd.Timedelta("1h")
        days = sorted(d for d in g["day"].unique() if d < t0[:10])[-10:]
        lo, hi = GAP.get(who, (None, None))
        x = f[(f["ts"] >= t0) & (f["ts"] <= end)]
        if lo:
            x = x[(x["ts"] < lo) | (x["ts"] > hi)]
        own, others = x[x["name"] == who], x[(x["name"] != who) & x["raw"].str.contains(pat(who))]
        # titles and other people's words in quotation marks do not count
        for tag, y in (("before", g[g["day"].isin(days)]), ("after", own), ("others about it", others)):
            t = y["raw"].str.replace(QUOTED, " ", regex=True)
            counts.append({"agent": who, "period": tag, "messages": len(t), **{k: round(100 * t.str.contains(rf"\b(?:{p})\b", case=False).mean()) for k, p in FAMILIES.items()}})
        for side, y in (("own", own), ("others", others)):
            for ts, name, raw in zip(y["ts"], y["name"], y["raw"]):
                ss = sentences(raw)
                for i, s in enumerate(ss):
                    # a sentence by others has to name the leaver or "you"
                    if ANY.search(QUOTED.sub(" ", s)) and (side == "own" or re.search(pat(who), s) or re.search(r"\byou", s, re.I)):
                        rows.append({"about": who, "side": side, "speaker": name, "ts": str(ts)[:19], "families": family(s), "before": hide_viewers(ss[i - 1]) if i else "",
                                     "sentence": hide_viewers(s), "after": hide_viewers(ss[i + 1]) if i + 1 < len(ss) else ""})
    return pd.DataFrame(rows), pd.DataFrame(counts)


if __name__ == "__main__":
    f, _ = prepare(Path("data") / REVISION[:8])
    phrases, counts = collect(f)
    OUT.mkdir(exist_ok=True)
    phrases.to_csv(OUT / "phrases.csv", index=False)
    counts.to_csv(OUT / "families.csv", index=False)
    print(phrases.groupby(["about", "side"]).size().unstack().to_string(), "\n\n% of messages with a word family\n", counts.to_string(index=False))
