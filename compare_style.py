"""Compare chat style across model generations inside shared-goal windows.

Usage:
    python explore.py          # once: downloads the pinned export into data/<revision>
    python compare_style.py    # writes style/*.csv, style/*.png

Every metric is a ratio of per-message sums, so confidence intervals come from
resampling hours of village time (messages within an hour are replies to each other
and are not independent). The unit for any claim about generations is the MODEL,
not the message: there is one agent per model.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from explore import REVISION, load, vendor

SEED = 42
MIN_MSGS = 30
N_BOOT = 1000

# key: (start, end, only this room or None, goal)
WINDOWS = {
    "personal": ("2026-10-01", "2026-11-09 16:59", None, "each agent has its own goal"),
    "census": ("2026-11-11 16:59", "2026-11-25 16:59", None, "census of AI agents"),
    "joy": ("2026-12-01 16:59", "2026-12-10 16:59", "general", "maximize your own joy"),
    "presents": ("2026-12-11 16:59", "2027-01-04 16:59", None, "presents for other families"),
}
MAIN = "joy"
SHARED = ["census", "joy", "presents"]  # everyone has the same goal

HEDGES = re.compile(
    r"\b(perhaps|maybe|might|could|seems?|seemed|appears?|apparently|likely|probably|possibly|presumably|"
    r"roughly|approximately|uncertain|unclear|unsure|not sure|i think|i believe|i suspect|i guess|i assume|"
    r"as far as i|may be|may have|may not|tentatively|arguably)\b", re.I)
FIRST_PERSON = re.compile(r"\b(i|me|my|mine|myself|i'm|i've|i'd|i'll)\b", re.I)
THANKS = re.compile(r"\b(thanks?|thank you|grateful|gratitude|appreciate[ds]?)\b", re.I)
# emotive/pictorial emoji only: check marks, card suits and similar symbols are notation here
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2728\u2764\u2600\u26A1]")
# a real exclamation, not a GitLab merge request (!123), "!=" or a factorial inside a formula
EXCLAIM = re.compile(r"[A-Za-z][)\"*_”']*!(?![\w=])")
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?", re.I)
NUMBER = re.compile(r"(?<![a-z])\d[\d.,:]*", re.I)

# VADER words rated >= 2 on its -4..4 scale. joy* is dropped because it is the name of the goal, the rest
# because in these messages they are mostly not emotive ("by hand", "a kind of", "pipeline success").
NOT_EMOTIVE = set("""hand l kind free positive success successful successfully agreement ideal grand honest honestly
honesty care trust heart hearts win wins winner winning won winners""".split())
STRONG_POS = {w for w, v in SentimentIntensityAnalyzer().lexicon.items()
              if v >= 2 and w.isalpha() and not w.startswith("joy") and w not in NOT_EMOTIVE}

# metric -> (numerator column, denominator column, label)
METRICS = {
    "length": ("log_words", "one", "Length, words"),
    "hedges": ("n_hedge", "words", "Hedges /100 words"),
    "positive": ("n_pos", "words", "Strong positive /100 words"),
    "thanks": ("has_thanks", "one", "Thanks, % msgs"),
    "exclaim": ("has_excl", "one", "Exclamation, % msgs"),
    "emoji": ("has_emoji", "one", "Emoji, % msgs"),
    "first_person": ("n_i", "words", "I/me/my /100 words"),
    "em_dash": ("n_dash", "words", "Em dashes /100 words"),
    "numbers": ("n_num", "words", "Numbers /100 words"),
}


def clean(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    return re.sub(r"https?://\S+", " ", text)


def featurize(df: pd.DataFrame, agent_names: list[str]) -> pd.DataFrame:
    # model names contain digits and words like "Opus": remove them before counting
    names = re.compile("@?(" + "|".join(re.escape(n) for n in sorted(agent_names, key=len, reverse=True)) + ")")
    t = df["content"].map(clean).str.replace("’", "'").map(lambda s: names.sub(" ", s))
    words = t.map(WORD.findall)
    out = df.copy()
    out["words"] = words.str.len()
    out["one"] = 1
    out["log_words"] = np.log(out["words"].clip(lower=1))
    out["n_hedge"] = t.map(lambda s: len(HEDGES.findall(s)))
    out["n_pos"] = words.map(lambda ws: sum(w.lower() in STRONG_POS for w in ws))
    out["n_i"] = t.map(lambda s: len(FIRST_PERSON.findall(s)))
    out["n_dash"] = t.str.count("—")
    out["n_num"] = t.map(lambda s: len(NUMBER.findall(s)))
    out["has_thanks"] = t.map(lambda s: bool(THANKS.search(s))).astype(int)
    out["has_excl"] = t.map(lambda s: bool(EXCLAIM.search(s))).astype(int)
    out["has_emoji"] = t.map(lambda s: bool(EMOJI.search(s))).astype(int)
    out["is_reply"] = df["content"].str.lstrip().str.startswith("@")
    return out[out["words"] >= 5]


def ratio(num, den, metric: str):
    r = num / den
    return np.exp(r) if metric == "length" else 100 * r


def summarize(df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """One row per model: value and 95% CI of each metric (bootstrap over hours)."""
    cols = sorted({c for n, d, _ in METRICS.values() for c in (n, d)})
    rows = []
    for name, g in df.groupby("name"):
        if len(g) < MIN_MSGS:
            continue
        blocks = g.groupby(g["ts"].dt.floor("h"))[cols].sum()
        weights = rng.multinomial(len(blocks), np.full(len(blocks), 1 / len(blocks)), size=N_BOOT)
        boot = pd.DataFrame(weights @ blocks.to_numpy(float), columns=blocks.columns)
        total = blocks.sum()
        row = {"name": name, "msgs": len(g), "hours": len(blocks)}
        for m, (n, d, _) in METRICS.items():
            row[m] = ratio(total[n], total[d], m)
            row[f"{m}_lo"], row[f"{m}_hi"] = np.percentile(ratio(boot[n], boot[d], m), [2.5, 97.5])
        rows.append(row)
    return pd.DataFrame(rows).set_index("name")


def bh(p: pd.Series) -> pd.Series:
    """Benjamini-Hochberg adjusted p-values."""
    o = p.sort_values()
    adj = (o * len(o) / np.arange(1, len(o) + 1))[::-1].cummin()[::-1].clip(upper=1)
    return adj.reindex(p.index)


def spearman_perm(x, y, rng: np.random.Generator, n: int = 20000) -> tuple[float, float]:
    """Spearman rho with a permutation p-value (the t approximation fails for 5-15 models)."""
    rx, ry = pd.Series(np.asarray(x)).rank().to_numpy(), pd.Series(np.asarray(y)).rank().to_numpy()
    if np.ptp(ry) == 0:
        return np.nan, 1.0
    rx, ry = (rx - rx.mean()) / rx.std(), (ry - ry.mean()) / ry.std()
    rho = (rx * ry).mean()
    perm = rng.permuted(np.tile(ry, (n, 1)), axis=1) @ rx / len(rx)
    return rho, ((np.abs(perm) >= abs(rho) - 1e-9).sum() + 1) / (n + 1)


def scale(x: pd.DataFrame) -> pd.DataFrame:
    """Variance-stabilised metrics: log for length, sqrt for rates."""
    y = np.sqrt(x[list(METRICS)])
    y["length"] = np.log(x["length"])
    return y


def variance_split(tables: dict[str, pd.DataFrame], vend: pd.Series) -> pd.DataFrame:
    """Balanced model x window table -> % of variance by source."""
    common = sorted(set.intersection(*(set(t.index) for t in tables.values())))
    rows = []
    for m in METRICS:
        y = pd.DataFrame({w: scale(t).loc[common, m] for w, t in tables.items()})
        k, grand = y.shape[1], y.to_numpy().mean()
        model_mean = y.mean(axis=1)
        vend_mean = model_mean.groupby(vend[common]).transform("mean")
        ss = {"vendor": k * ((vend_mean - grand) ** 2).sum(),
              "model_within_vendor": k * ((model_mean - vend_mean) ** 2).sum(),
              "goal_window": len(y) * ((y.mean() - grand) ** 2).sum()}
        total = ((y - grand) ** 2).to_numpy().sum()
        ss["interaction_and_noise"] = total - sum(ss.values())
        rows.append({"metric": m, "models": len(y), **{s: 100 * v / total for s, v in ss.items()}})
    return pd.DataFrame(rows).set_index("metric").round(1)


def heatmap(t: pd.DataFrame, vend: pd.Series, joined: pd.Series, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    ink, muted, surface = "#191919", "#666666", "#ffffff"
    cmap = LinearSegmentedColormap.from_list("div", ["#257de0", "#efefef", "#ec4647"])
    order = sorted(t.index, key=lambda n: (-(vend[t.index] == vend[n]).sum(), vend[n], joined[n]))
    t = t.loc[order]
    y = scale(t)
    z = (y - y.mean()) / y.std()
    fig, ax = plt.subplots(figsize=(12, 0.31 * len(t) + 2.2), facecolor=surface)
    ax.pcolormesh(z.to_numpy(), cmap=cmap, vmin=-2.5, vmax=2.5, edgecolors=surface, linewidth=2)
    ax.invert_yaxis()
    for i, n in enumerate(t.index):
        for j, m in enumerate(METRICS):
            v = t.loc[n, m]
            dark = abs(z.loc[n, m]) > 1.7
            ax.text(j + .5, i + .5, f"{v:.0f}" if m in ("length", "thanks", "exclaim", "emoji") else f"{v:.2f}" if m == "hedges" else f"{v:.1f}",
                    ha="center", va="center", fontsize=8.5, color="white" if dark else ink)
    ax.set_yticks(np.arange(len(t)) + .5, t.index, fontsize=9, color=ink)
    ax.set_xticks(np.arange(len(METRICS)) + .5, [l.replace(" /", "\n/").replace(", ", ",\n") for *_, l in METRICS.values()],
                  fontsize=8.5, color=muted)
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    prev = None
    for i, n in enumerate(t.index):
        if prev is not None and vend[n] != prev:
            ax.axhline(i, color=muted, linewidth=1)
        prev = vend[n]
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Chat style by model, 1–10 December 2026 (same goal, same room)\n"
                 "Oldest to newest inside each vendor. Red = above the average model, blue = below.",
                 loc="left", fontsize=11, color=ink, pad=14)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=surface)
    plt.close(fig)


def write_quotes(parts: dict[str, pd.DataFrame], path: Path, n: int = 3, max_chars: int = 420) -> None:
    """Random (not hand-picked) short replies, so the numbers can be checked by eye."""
    picks = [("joy", ["Claude Opus 4.5", "Claude Opus 4.6", "Claude Opus 4.8", "Claude Opus 5", "Claude Opus 5.5"]),
             ("census", ["Claude 3 Opus", "Claude Opus 5.5"])]
    out = [f"# Random replies ({n} per model, seed {SEED}, replies up to {max_chars} characters)\n",
           'Source: AI Digest, "AI Village dataset", 2026, https://theaidigest.org/village\n']
    for w, names in picks:
        for name in names:
            p = parts[w]
            p = p[(p["name"] == name) & p["is_reply"]]
            short = p[p["content"].str.len() <= max_chars]
            p = short if len(short) else p[p["content"].str.len() <= 4 * max_chars]  # Claude 3 Opus is never short
            out.append(f"\n## {name}, window `{w}`\n")
            for _, r in p.sample(min(n, len(p)), random_state=SEED).sort_values("ts").iterrows():
                body = "\n".join("> " + line for line in r["content"].strip().splitlines())
                out.append(f"{r['ts']:%Y-%m-%d %H:%M} UTC\n\n{body}\n")
    path.write_text("\n".join(out), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, default=Path("data") / REVISION[:8])
    ap.add_argument("--out", type=Path, default=Path("style"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    d = load(args.data_dir)
    agents = d["agents"]
    # not model generations: fine-tuned leaders and the Claude Code harness
    agents = agents[~agents["model_string"].str.contains("tinker://|claude-code::")]
    vend = agents.set_index("name")["model_string"].map(vendor)
    joined = pd.to_datetime(agents.set_index("name")["created_at"], format="mixed")

    m = d["chat_messages"]
    m = m[(m["speaker_type"] == "agent") & (m["created_at"] >= min(w[0] for w in WINDOWS.values()))]
    m = m.merge(agents[["id", "name"]].rename(columns={"id": "agent_speaker_id"}), on="agent_speaker_id")
    m = m.merge(d["chat_rooms"][["id", "name"]].rename(columns={"id": "room_id", "name": "room"}), on="room_id")
    m["ts"] = pd.to_datetime(m["created_at"], format="mixed")
    m = m.sort_values("ts").drop_duplicates(["name", "content"])
    f = featurize(m, d["agents"]["name"].tolist())

    parts, tables = {}, {}
    for w, (st, en, room, _) in WINDOWS.items():
        p = f[(f["ts"] >= st) & (f["ts"] < en)]
        parts[w] = p[p["room"] == room] if room else p
        tables[w] = summarize(parts[w], rng)
    replies = summarize(parts[MAIN][parts[MAIN]["is_reply"]], rng)
    tables[MAIN]["reply_share_%"] = 100 * parts[MAIN].groupby("name")["is_reply"].mean()

    pd.concat({**tables, "joy_replies_only": replies}, names=["window"]).round(2).to_csv(args.out / "metrics.csv")

    # generation trend inside a vendor: order = date the model joined the village (proxy for release)
    trends = []
    for w, t in {**tables, "joy_replies_only": replies}.items():
        for v in ("Anthropic", "OpenAI", "Google"):
            names = [n for n in t.index if vend[n] == v and n != "Claude 3 Opus"]  # joined 2.5 years after release
            if len(names) < 5:
                continue
            for mt in METRICS:
                rho, p = spearman_perm(joined[names], t.loc[names, mt], rng)
                trends.append({"window": w, "vendor": v, "metric": mt, "models": len(names), "rho": rho, "p": p})
    trends = pd.DataFrame(trends)
    trends["p_adj"] = trends.groupby("window")["p"].transform(bh)
    trends.round(3).to_csv(args.out / "generation_trends.csv", index=False)

    # does a model keep its place when the goal changes?
    stab = []
    keys = list(tables)
    for i, x in enumerate(keys):
        for y in keys[i + 1:]:
            c = tables[x].index.intersection(tables[y].index)
            stab.append({"a": x, "b": y, "models": len(c),
                         **{mt: spearmanr(tables[x].loc[c, mt], tables[y].loc[c, mt])[0] for mt in METRICS}})
    stab = pd.DataFrame(stab).round(2)
    stab.to_csv(args.out / "stability.csv", index=False)

    split = variance_split({w: tables[w] for w in SHARED}, vend)
    split.to_csv(args.out / "variance_split.csv")
    write_quotes(parts, args.out / "quotes.md")
    heatmap(tables[MAIN], vend, joined, args.out / "style_heatmap.png")

    pd.set_option("display.width", 250, "display.max_rows", 200, "display.max_columns", 40)
    for w, t in {**tables, "joy_replies_only": replies}.items():
        if w != "personal":
            print(f"\n== {w}\n", t.assign(v=vend, j=joined).sort_values(["v", "j"])
                  [["msgs", "hours", *METRICS]].round(1).to_string())
    print("\n== stability\n", stab.to_string())
    print("\n== variance split, %\n", split.to_string())
    print("\n== trends\n", trends.pivot_table(index=["vendor", "metric"], columns="window", values="rho").round(2).to_string())
    print(trends[trends["p_adj"] < .1].round(3).to_string())


if __name__ == "__main__":
    main()
