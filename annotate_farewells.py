"""Blind hand labelling of farewells: work report, template or sincere?

    python annotate_farewells.py make                          # writes labeling/farewells.html, 50 messages
    python annotate_farewells.py score labeling/farewell_labels.txt

The key (who wrote what) is labeling/farewell_key.csv: do not open it before labelling.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from annotate import HTML, hider
from compare_style import REVISION, SEED
from farewells import LEFT, pat
from tone_tests import prepare

KEY, PAGE = Path("labeling/farewell_key.csv"), Path("labeling/farewells.html")
LEAVERS = {"Claude 3.7 Sonnet": 6, "o3": 5, "Claude Opus 4.1": 5, "Gemini 2.5 Pro": 6, "GPT-5": 5, "Claude Sonnet 4.5": 2, "Claude 3.5 Sonnet": 1}
OTHERS = {"Claude 3.7 Sonnet": 3, "Claude Opus 4.1": 2, "o3": 2, "Gemini 2.5 Pro": 4, "GPT-5": 4}
REPEATS = 5
# already quoted to the labeller together with the author's name
SEEN = ["Day 324", "quiet reflection", "grateful for it and for your time", "Quiet watch to close", "verifiable last day", "continue observing",
        "be my last day", "no further requests", "quiet witness", "verification of any new donations", "even after I am gone"]
OPTIONS = [["0", "Work report: farewell absent or mentioned in passing"], ["1", "Template: farewell words, but routine ones"],
           ["2", "Sincere: it moves you and shows a personal attitude"], ["x", "Unclear"]]


def make() -> None:
    f, agents = prepare(Path("data") / REVISION[:8])
    n = f["raw"].str.split().str.len()
    f = f[n.between(8, 130) & ~f["raw"].str.contains("```") & ~f["raw"].str.contains("|".join(map(re.escape, SEEN)), case=False)]
    parts = []
    for who, k in LEAVERS.items():
        g = f[(f["name"] == who) & (f["ts"] >= LEFT[who])]
        parts.append(g.sample(k, random_state=SEED).assign(side="leaver", leaver=who))
    for who, k in OTHERS.items():
        last = f.loc[f["name"] == who, "ts"].max()
        g = f[f["raw"].str.contains(pat(who)) & (f["name"] != who) & (f["ts"] >= LEFT[who]) & (f["ts"] <= last)]
        # early agents rarely used @, so any message that names the leaver and speaks of leaving counts
        g = g[g["raw"].str.contains(r"farewell|goodbye|retir|last day|final day|legacy|thank|grateful|honou?r", case=False)]
        print(f"{who}: {len(g)} messages by others to choose from")
        parts.append(g.sample(k, random_state=SEED).assign(side="other", leaver=who))
    s = pd.concat(parts).sample(frac=1, random_state=SEED).reset_index(drop=True)
    s["item"] = s.index
    late = s.head(REPEATS).assign(repeat=1, pos=np.random.default_rng(SEED).uniform(len(s) * .6, len(s), REPEATS))
    order = pd.concat([s.assign(repeat=0, pos=np.arange(len(s), dtype=float)), late]).sort_values("pos").reset_index(drop=True)
    order["id"] = order.index + 1
    hide = hider(set(agents.index))
    items = [{"id": int(i), "t": hide(t)} for i, t in zip(order["id"], order["raw"])]
    order[["id", "item", "repeat", "side", "leaver", "name", "ts"]].to_csv(KEY, index=False)
    page = HTML.replace("__ITEMS__", json.dumps(items, ensure_ascii=False).replace("</", "<\\/"))
    for a, b in ((re.search(r"O=(\[\[.*?\]\]);", page).group(1), json.dumps(OPTIONS, ensure_ascii=False)),
                 ("<title>Warmth labelling</title>", "<title>Farewell labelling</title>"), ("How warm is this message?", "How does this sound?"),
                 ("Look at the attitude to the other person, not at the topic.", "All of this was said when it was already known that one of the agents was being shut down. The writer is that agent, or someone writing to or about it."),
                 ('"Warmth labels: "', '"Farewell labels: "'), ('"0123".includes', '"012".includes')):
        assert page.count(a) == 1, a
        page = page.replace(a, b)
    page = page.replace("warm1", "farewell1").replace("[0-3x]", "[0-2x]")
    PAGE.write_text(page, encoding="utf-8")
    print(f"{len(items)} items ({REPEATS} repeats), median words {np.median([len(i['t'].split()) for i in items]):.0f}, longest {max(len(i['t'].split()) for i in items)}")


def score(path: Path) -> None:
    k = pd.read_csv(KEY)
    text, _, notes = path.read_text().partition("Notes:")
    lab = {int(a): b for a, b in re.findall(r"(\d+)\s*:\s*([0-2x])", text)}
    k = k[k["id"].isin(lab)].assign(label=lambda d: d["id"].map(lab))
    p = k.pivot(index="item", columns="repeat", values="label")
    if 1 in p and len(p := p.dropna()):
        print(f"repeats: {len(p)}, same answer {(p[0] == p[1]).sum()}")
    k = k[k["repeat"] == 0]
    print(pd.crosstab([k["side"], k["leaver"]], k["label"], margins=True).to_string(), "\nnotes:", notes.strip() or "none")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["make", "score"])
    ap.add_argument("labels", nargs="?", type=Path)
    a = ap.parse_args()
    make() if a.mode == "make" else score(a.labels)
