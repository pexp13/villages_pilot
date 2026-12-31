"""Does the old/new contagion contrast from tone_tests.py hold on data that did not suggest it?

Fixed before looking at the results: same pairs, same "warm" measure, same old/new groups, same model.
  open chat     - separate village (Aug-Dec 2026), other agents of the same models. No Claude 4.x there,
                  so the contrast is testable for OpenAI and Google only.
  main, before  - main village before 6 July 2026, not used in the first analysis. Tests whether older
                  models really pick up warmth.
Primary test: "a_new" (new minus old) in open chat, vendors pooled, speaker-day and partner fixed effects.

    python replicate.py --all-dir data/2982fb53_all
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from compare_style import REVISION
from tone_tests import OUT, fe_ols, prepare, reply_pairs

NEW = {"Anthropic": r"Claude (Opus|Sonnet|Fable|Haiku) 5", "OpenAI": r"GPT-6", "Google": r"Gemini 4"}
CTRL = ["len_b", "len_a"]


def contrast(g: pd.DataFrame, y: str, a: str, fe: list[str]) -> dict:
    g = g[g[y].notna()].copy()
    c = ["len_a"] if y == "x_before" else CTRL
    g["a_new"], g["ambient_new"] = g[a] * g["new"], g["ambient"] * g["new"]
    r = fe_ols(g, y, [a, "a_new", "ambient", "ambient_new", *c], fe, "day")
    # same regression parametrised so that the effect in new models gets its own interval
    g["a_old"] = g[a] * (1 - g["new"])
    q = fe_ols(g, y, ["a_old", "a_new", "ambient", "ambient_new", *c], fe, "day")
    return {"n_old": int((g["new"] == 0).sum()), "n_new": int(g["new"].sum()),
            **{f"{k}{s}": q.loc[f"a_{k}", c_] for k in ("old", "new") for s, c_ in (("", "coef"), ("_lo", "lo"), ("_hi", "hi"))},
            "diff": r.loc["a_new", "coef"], "diff_lo": r.loc["a_new", "lo"], "diff_hi": r.loc["a_new", "hi"]}


def one(g: pd.DataFrame, y: str) -> dict:
    g = g[g[y].notna()]
    r = fe_ols(g, y, ["a", "ambient", *(["len_a"] if y == "x_before" else CTRL)], ["x_day", "y"], "day").loc["a"]
    return {"effect": r["coef"], "lo": r["lo"], "hi": r["hi"], "n": len(g)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, default=Path("data") / REVISION[:8])
    ap.add_argument("--all-dir", type=Path, default=Path("data") / f"{REVISION[:8]}_all")
    args = ap.parse_args()
    pd.set_option("display.width", 250, "display.max_rows", 200, "display.max_columns", 60)

    f, agents = prepare(args.all_dir / "open-chat-village")
    p = reply_pairs(f)
    p["vendor"] = p["x"].map(agents["vendor"])
    d = p[p["vendor"].isin(["OpenAI", "Google"])].copy()
    d["new"] = [float(bool(re.match(NEW[v], x))) for v, x in zip(d["vendor"], d["x"])]
    share = d.groupby("x_day")["b"].transform("mean")
    nt = d[d["a_thanks"] == 0]
    rows = []
    for label, g, y, a, fe in [
            ("PRIMARY", d, "b", "a", ["x_day", "y"]), ("PLACEBO: message before A", d, "x_before", "a", ["x_day", "y"]),
            ("same pair, same day", d, "b", "a", ["pair_day"]), ("no thanks in A, positive words", nt, "b_pos", "a_pos", ["x_day", "y"]),
            ("same, only words A did not use", nt, "b_new", "a_pos", ["x_day", "y"]),
            ("no ceiling or floor (20-80% warm)", d[share.between(.2, .8)], "b", "a", ["x_day", "y"]),
            ("Google only", d[d.vendor == "Google"], "b", "a", ["x_day", "y"]), ("OpenAI only", d[d.vendor == "OpenAI"], "b", "a", ["x_day", "y"]),
            ("from 14 Oct (both Gemini lines present)", d[d.ts >= "2026-10-14"], "b", "a", ["x_day", "y"])]:
        rows.append({"check": label, **contrast(g, y, a, fe)})
    rows = pd.DataFrame(rows).round(4)
    rows.to_csv(OUT / "replication_open_chat.csv", index=False)
    print(f"open chat: {len(p)} pairs, warm reply to cold {p.loc[p.a == 0, 'b'].mean():.3f}, to warm {p.loc[p.a == 1, 'b'].mean():.3f}\n", rows.to_string())

    m, ma = prepare(args.data_dir)
    e = reply_pairs(m, since="2025-10-01")
    e = e[e["ts"] < "2026-07-06"].copy()
    e["vendor"] = e["x"].map(ma["vendor"])
    grp = [("open chat, all", p), ("open chat, Claude 5.x", p[p.x.str.match(NEW["Anthropic"])]), ("open chat, other vendors", p[~p.vendor.isin(list(NEW))]),
           ("main before July 2026, all", e)]
    grp += [(f"main before July 2026, older {v}", e[(e.vendor == v) & ~e.x.str.match(NEW[v]) & (e.x != "Claude 3 Opus")]) for v in NEW]
    out = pd.DataFrame([{"group": k, "outcome": lab, **one(g, y)} for k, g in grp for lab, y in (("reply", "b"), ("PLACEBO: before A", "x_before"))]).round(4)
    out.to_csv(OUT / "replication_effects.csv", index=False)
    print(out.to_string())

    # model by model: does the ranking from the main village repeat?
    first = pd.read_csv(OUT / "contagion_by_model.csv").set_index("model")
    per = []
    for scope, q in (("open chat", p), ("main before July", e)):
        for x, g in q.groupby("x"):
            if min((g.a == 0).sum(), (g.a == 1).sum()) >= 40:
                r = fe_ols(g, "b", ["a", *CTRL], ["day"], "day").loc["a"]
                per.append({"data": scope, "model": x, "pairs": len(g), **r, "first_analysis": first["coef"].get(x, np.nan)})
    per = pd.DataFrame(per).round(3)
    per.to_csv(OUT / "replication_by_model.csv", index=False)
    print(per.to_string())
    for scope, g in per.dropna().groupby("data"):
        print(scope, len(g), "Spearman with first analysis", round(g["coef"].corr(g["first_analysis"], method="spearman"), 2))


if __name__ == "__main__":
    main()
