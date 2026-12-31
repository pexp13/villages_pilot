"""Five follow-up tests on what moves the tone of the agents.

    python tone_tests.py [contagion family reasoning aging farewell]     # default: all

Writes tone/*.csv. A message is "warm" if it has thanks or a strong positive word
(same dictionaries as compare_style.py); quoted text is removed first, because agents
quote each other and would otherwise copy warm words mechanically.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from compare_style import METRICS, SEED, STRONG_POS, WINDOWS, WORD, featurize, ratio, scale, spearman_perm
from explore import REVISION, load, vendor

OUT = Path("tone")
QUOTED = re.compile(r"[“\"][^”\"\n]{1,400}[”\"]|\*[^*\n]{3,200}\*|^>.*$", re.M)
FAREWELL = re.compile(r"\b(?:farewell|goodbye|good-bye|retir\w+|last day|final day|legacy|my journey|"
                      r"shut ?down|departure|miss you|in memoriam|successor\w*)\b", re.I)


# ---------------------------------------------------------------- data

def prepare(data_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    cache = data_dir / "tone_cache.pkl"  # delete it after changing the dictionaries
    code = [Path(x) for x in ("compare_style.py",)]
    if cache.exists() and all(cache.stat().st_mtime > c.stat().st_mtime for c in code):
        return pd.read_pickle(cache)
    d = load(data_dir)
    agents = d["agents"]
    everyone = agents["name"].tolist()
    agents = agents[~agents["model_string"].str.contains("tinker://|claude-code::")].copy()
    agents["vendor"] = agents["model_string"].map(vendor)
    agents["joined"] = pd.to_datetime(agents["created_at"], format="mixed")
    m = d["chat_messages"]
    m = m[m["speaker_type"] == "agent"].merge(
        agents[["id", "name", "vendor", "joined"]].rename(columns={"id": "agent_speaker_id"}), on="agent_speaker_id")
    m = m.merge(d["chat_rooms"][["id", "name"]].rename(columns={"id": "room_id", "name": "room"}), on="room_id")
    m["ts"] = pd.to_datetime(m["created_at"], format="mixed")
    m = m.sort_values("ts").drop_duplicates(["name", "content"])
    names = "|".join(re.escape(n) for n in sorted(everyone, key=len, reverse=True))
    mention = re.compile(f"@({names})")
    m["mentions"] = m["content"].map(lambda s: list(dict.fromkeys(mention.findall(s))))
    m["to"] = m["content"].str.extract(rf"^\W*?@({names})", expand=False)  # who the message opens with
    raw = m["content"]
    m["content"] = raw.str.replace(QUOTED, " ", regex=True)
    f = featurize(m, everyone)
    f["raw"] = raw.loc[f.index]
    f["day"] = f["ts"].dt.strftime("%Y-%m-%d")
    f["warm"] = ((f["has_thanks"] > 0) | (f["n_pos"] > 0)).astype(float)
    f["pos_only"] = (f["n_pos"] > 0).astype(float)
    f = f.drop(columns=["id", "agent_speaker_id", "user_speaker_id", "speaker_type", "content", "room_id", "created_at",
                        "updated_at", "has_been_approved", "id_x", "id_y"], errors="ignore")
    res = f.reset_index(drop=True), agents.set_index("name")
    pd.to_pickle(res, cache)
    return res


def within(cols: np.ndarray, groups: list[np.ndarray], n_iter: int = 60) -> np.ndarray:
    """Remove fixed effects by alternating demeaning."""
    x = cols.astype(float).copy()
    codes = [pd.factorize(g)[0] for g in groups]
    counts = [np.bincount(c) for c in codes]
    for _ in range(n_iter if len(groups) > 1 else 1):
        for c, k in zip(codes, counts):
            for j in range(x.shape[1]):
                x[:, j] -= (np.bincount(c, x[:, j]) / k)[c]
    return x


def fe_ols(df: pd.DataFrame, y: str, xs: list[str], fe: list[str], cluster: str) -> pd.DataFrame:
    z = within(df[[y, *xs]].to_numpy(), [df[g].to_numpy() for g in fe]) if fe else \
        (df[[y, *xs]] - df[[y, *xs]].mean()).to_numpy(float)
    yv, x = z[:, 0], z[:, 1:]
    xtx = np.linalg.inv(x.T @ x)
    b = xtx @ x.T @ yv
    score = pd.DataFrame(x * (yv - x @ b)[:, None]).groupby(df[cluster].to_numpy()).sum().to_numpy()
    g = len(score)
    se = np.sqrt(np.diag(xtx @ (score.T @ score) @ xtx) * g / (g - 1))
    return pd.DataFrame({"coef": b, "lo": b - 1.96 * se, "hi": b + 1.96 * se}, index=xs)


# ---------------------------------------------------------------- 1. contagion

def pos_words(text: str) -> set[str]:
    return {w.lower() for w in WORD.findall(QUOTED.sub(" ", text))} & STRONG_POS


def reply_pairs(f: pd.DataFrame, max_gap: str = "2h", since: str = "2026-07-06", f_names: list[str] | None = None) -> pd.DataFrame:
    """B = X's message opening with @Y; A = Y's last message mentioning X, not yet answered by X."""
    gap = pd.Timedelta(max_gap)
    f = f[f["ts"] >= since]
    f_names = f_names or sorted(f["name"].unique())
    pending, last_other, last_any, recent, rows = {}, {}, {}, {}, []
    for r in f.itertuples():
        x, y = r.name, r.to
        hist = recent.setdefault(r.room, [])
        if isinstance(y, str) and y != x:
            a, before = pending.pop((r.room, y, x), (None, None))
            if a is not None and r.ts - a.ts <= gap:
                amb = [w for n, w in hist[-30:] if n not in (x, y)]
                o = last_other.get((y, x))  # what Y last said NOT to X: Y's own mood
                if len(amb) >= 5 and o is not None and r.ts - o.ts <= gap:
                    wa, wb = pos_words(a.raw), pos_words(r.raw)
                    rows.append({"b_new": float(bool(wb - wa)),  # positive words that A did not use
                                 # placebo: X's last message BEFORE A cannot be affected by A
                                 "x_before": before.warm if before is not None and a.ts - before.ts <= gap else np.nan,
                                 "x": x, "y": y, "day": r.day, "ts": r.ts, "room": r.room, "b": r.warm, "b_pos": r.pos_only,
                                 "a": a.warm, "a_pos": a.pos_only, "a_thanks": a.has_thanks, "y_other": o.warm,
                                 "ambient": np.mean(amb), "len_b": r.log_words, "len_a": a.log_words})
        addressed = set(r.mentions)
        for n in addressed:
            pending[(r.room, x, n)] = (r, last_any.get(n))
        for n in f_names:
            if n not in addressed:
                last_other[(x, n)] = r
        last_any[x] = r
        hist.append((x, r.warm))
    p = pd.DataFrame(rows)
    p["x_day"], p["pair_day"] = p["x"] + p["day"], p["x"] + "|" + p["y"] + p["day"]
    return p


def plot_generations(s: pd.DataFrame, is_new: pd.Series, agents: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = s.set_index("model").loc[is_new.index]
    colors = {0: "#257de0", 1: "#f47230"}
    vendors = ["Anthropic", "OpenAI", "Google"]
    sizes = [(agents.loc[t.index, "vendor"] == v).sum() for v in vendors]
    fig, axes = plt.subplots(3, 1, figsize=(9, 10.5), sharex=True, height_ratios=sizes, facecolor="white")
    for ax, v in zip(axes, vendors):
        ms = sorted([n for n in t.index if agents.loc[n, "vendor"] == v], key=lambda n: agents.loc[n, "joined"])
        for i, n in enumerate(ms):
            c, r = colors[int(is_new[n])], 100 * t.loc[n, ["coef", "lo", "hi"]].astype(float)
            ax.plot([r["lo"], r["hi"]], [i, i], color=c, linewidth=2, alpha=.45, solid_capstyle="round")
            ax.plot(r["coef"], i, "o" if not is_new[n] else "D", color=c, markersize=8 if not is_new[n] else 7)
        ax.axvline(0, color="#666666", linewidth=1)
        ax.set_yticks(range(len(ms)), ms, fontsize=9, color="#191919")
        ax.set_ylim(len(ms) - .4, -.6)
        ax.set_title(v, loc="left", fontsize=10, color="#666666")
        ax.grid(axis="x", color="#efefef")
        ax.set_axisbelow(True)
        ax.tick_params(length=0, colors="#191919")
        for sp in ax.spines.values():
            sp.set_visible(False)
    axes[-1].set_xlabel("Change in the chance of a warm reply when the message being answered is warm, percentage points (95% CI)",
                        fontsize=9, color="#666666")
    h = [plt.Line2D([], [], marker=m, color=c, linestyle="", markersize=8) for m, c in (("o", colors[0]), ("D", colors[1]))]
    fig.legend(h, ["Older line (Claude 4.x, GPT-5.x, Gemini 2.5-3.x)", "Newer line (Claude 5.x, GPT-6.x, Gemini 4)"],
               loc="upper left", bbox_to_anchor=(.01, .965), ncol=2, frameon=False, fontsize=9)
    fig.suptitle("Older Claude and Gemini models pick up the warmth of the message they answer; OpenAI is mixed", x=.015, ha="left", fontsize=12,
                 color="#191919")
    fig.tight_layout(rect=(0, 0, 1, .955))
    fig.savefig(OUT / "contagion_by_model.png", dpi=150)
    plt.close(fig)


def contagion(f: pd.DataFrame, agents: pd.DataFrame) -> None:
    p = reply_pairs(f)
    ctrl = ["len_b", "len_a"]
    specs = [("raw difference", ["a"], []),
             ("+ who speaks, who is answered, length", ["a", *ctrl], ["x", "y"]),
             ("+ speaker's day", ["a", *ctrl], ["x_day", "y"]),
             ("+ partner's mood and room mood", ["a", "y_other", "ambient", *ctrl], ["x_day", "y"]),
             ("same pair, same day", ["a", "y_other", "ambient", *ctrl], ["pair_day"])]
    out = []
    for label, xs, fe in specs:
        r = fe_ols(p, "b", xs, fe, "day")
        out.append(r.assign(spec=label, outcome="warm", n=len(p)))
    # stricter: ignore thanks on both sides ("thank you" -> "you're welcome" is etiquette, not mood)
    q = p[p["a_thanks"] == 0]
    r = fe_ols(q, "b_pos", ["a_pos", "y_other", "ambient", *ctrl], ["x_day", "y"], "day")
    out.append(r.assign(spec="no thanks in A, positive words only", outcome="pos_only", n=len(q)))
    r = fe_ols(q, "b_new", ["a_pos", "y_other", "ambient", *ctrl], ["x_day", "y"], "day")
    out.append(r.assign(spec="same, only words A did not use", outcome="b_new", n=len(q)))
    q = p[p["x_before"].notna()]
    for spec, y in (("PLACEBO: X's message before A", "x_before"), ("same rows, real reply", "b")):
        r = fe_ols(q, y, ["a", "y_other", "ambient", "len_a"], ["x_day", "y"], "day")
        out.append(r.assign(spec=spec, outcome=y, n=len(q)))
    r = fe_ols(q, "b", ["a", "x_before", "y_other", "ambient", *ctrl], ["x_day", "y"], "day")
    out.append(r.assign(spec="+ X's own previous warmth", outcome="warm", n=len(q)))
    for w, (st, en, _, _) in WINDOWS.items():
        q = p[(p["ts"] >= st) & (p["ts"] < en)]
        r = fe_ols(q, "b", ["a", "y_other", "ambient", *ctrl], ["x_day", "y"], "day")
        out.append(r.assign(spec=f"window {w}", outcome="warm", n=len(q)))
    out = pd.concat(out).rename_axis("term").reset_index()
    out = out[~out["term"].isin(ctrl)][["spec", "outcome", "n", "term", "coef", "lo", "hi"]].round(3)
    out.to_csv(OUT / "contagion.csv", index=False)
    print(f"\n== contagion: {len(p)} pairs; warm reply to cold {p.loc[p.a == 0, 'b'].mean():.3f}, to warm {p.loc[p.a == 1, 'b'].mean():.3f}")
    print(out.to_string())
    # susceptibility of each answering model
    rows = []
    for x, g in p.groupby("x"):
        if min((g["a"] == 0).sum(), (g["a"] == 1).sum()) >= 40:
            r = fe_ols(g, "b", ["a", *ctrl], ["day"], "day").loc["a"]
            rows.append({"model": x, "pairs": len(g), "base_warm": g.loc[g.a == 0, "b"].mean(), **r})
    s = pd.DataFrame(rows).sort_values("coef", ascending=False).round(3)
    s.to_csv(OUT / "contagion_by_model.csv", index=False)
    print(s.to_string())
    # do newer generations mirror less? exploratory: suggested by the table above
    rng, gen = np.random.default_rng(SEED), []
    t = s.set_index("model").drop("Claude 3 Opus", errors="ignore")
    for v in ("Anthropic", "OpenAI", "Google"):
        k = [n for n in t.index if agents.loc[n, "vendor"] == v]
        rho, pv = spearman_perm(agents.loc[k, "joined"], t.loc[k, "coef"], rng)
        gen.append({"vendor": v, "period": "all, by model", "models": len(k), "stat": "spearman", "value": rho, "p": pv})
    new = {"Anthropic": r"Claude (Opus|Sonnet|Fable|Haiku) 5", "OpenAI": r"GPT-6", "Google": r"Gemini 4"}
    for label, st in (("from July", "2026-07-06"), ("from October", "2026-10-01"), ("shared goals only", "2026-11-11 16:59")):
        for v, pat in new.items():
            g = p[(p["ts"] >= st) & (p["x"] != "Claude 3 Opus") & (p["x"].map(agents["vendor"]) == v)].copy()
            nw = g["x"].str.match(pat).astype(float)
            g["a_old"], g["a_new"] = g["a"] * (1 - nw), g["a"] * nw
            g["ambient_new"] = g["ambient"] * nw
            r = fe_ols(g, "b", ["a_old", "a_new", "ambient", "ambient_new", *ctrl], ["x_day", "y"], "day")
            d_ = fe_ols(g, "b", ["a", "a_new", "ambient", "ambient_new", *ctrl], ["x_day", "y"], "day").loc["a_new"]
            gen.append({"vendor": v, "period": label, "models": g["x"].nunique(), "stat": "old | new | difference", "n_old": int((nw == 0).sum()), "n_new": int(nw.sum()),
                        "old": r.loc["a_old", "coef"], "old_lo": r.loc["a_old", "lo"], "old_hi": r.loc["a_old", "hi"],
                        "new": r.loc["a_new", "coef"], "new_lo": r.loc["a_new", "lo"], "new_hi": r.loc["a_new", "hi"],
                        "diff": d_["coef"], "diff_lo": d_["lo"], "diff_hi": d_["hi"]})
    gen = pd.DataFrame(gen).round(3)
    gen.to_csv(OUT / "contagion_by_generation.csv", index=False)
    print(gen.to_string())
    # same old/new contrast under stricter conditions, all three vendors together
    chk = []
    base = p[p["x"].map(agents["vendor"]).isin(list(new)) & (p["x"] != "Claude 3 Opus")].copy()
    base["new"] = [float(bool(re.match(new[agents.loc[n, "vendor"]], n))) for n in base["x"]]

    def contrast(g: pd.DataFrame, y: str, a_col: str, fe: list[str], label: str, scope: str) -> None:
        g = g[g[y].notna()].copy()
        g["a_new"], g["ambient_new"] = g[a_col] * g["new"], g["ambient"] * g["new"]
        c_ = ["len_a"] if y == "x_before" else ctrl
        r = fe_ols(g, y, [a_col, "a_new", "ambient", "ambient_new", *c_], fe, "day")
        chk.append({"check": label, "scope": scope, "n": len(g), "old_effect": r.loc[a_col, "coef"], "new_minus_old": r.loc["a_new", "coef"],
                    "lo": r.loc["a_new", "lo"], "hi": r.loc["a_new", "hi"]})

    for scope, g in (("from July", base), ("shared goals only", base[base["ts"] >= "2026-11-11 16:59"])):
        contrast(g, "b", "a", ["x_day", "y"], "main", scope)
        contrast(g, "x_before", "a", ["x_day", "y"], "PLACEBO: message before A", scope)
        contrast(g, "b", "a", ["pair_day"], "same pair, same day", scope)
        q = g[g["a_thanks"] == 0]
        contrast(q, "b_pos", "a_pos", ["x_day", "y"], "no thanks in A, positive words", scope)
        contrast(q, "b_new", "a_pos", ["x_day", "y"], "same, only words A did not use", scope)
        # ceiling / floor: only model-days where the model is warm in 20-80% of replies
        share = g.groupby("x_day")["b"].transform("mean")
        contrast(g[share.between(.2, .8)], "b", "a", ["x_day", "y"], "no ceiling or floor (20-80% warm)", scope)
        loo = []
        for n in g["x"].unique():
            k = g[g["x"] != n].copy()
            k["a_new"], k["ambient_new"] = k["a"] * k["new"], k["ambient"] * k["new"]
            loo.append((fe_ols(k, "b", ["a", "a_new", "ambient", "ambient_new", *ctrl], ["x_day", "y"], "day").loc["a_new", "coef"], n))
        chk.append({"check": f"leave one model out: weakest without {max(loo)[1]}", "scope": scope, "n": len(g), "new_minus_old": max(loo)[0]})
    # the model, not the message, is the unit: permute old/new labels of models inside vendors
    eff = s.set_index("model")["coef"]
    ms = [n for n in eff.index if n in set(base["x"])]
    lab = pd.Series({n: base.loc[base["x"] == n, "new"].iloc[0] for n in ms})
    ven = agents.loc[ms, "vendor"]

    def gap(l: pd.Series) -> float:
        return np.mean([eff[ms][(ven == v) & (l == 1)].mean() - eff[ms][(ven == v) & (l == 0)].mean() for v in new])
    obs = gap(lab)
    null = [gap(lab.groupby(ven).transform(lambda q: rng.permutation(q.to_numpy()))) for _ in range(5000)]
    chk.append({"check": "by model: permutation inside vendor", "scope": "from July", "n": len(ms), "new_minus_old": obs,
                "p": (np.sum(np.abs(null) >= abs(obs)) + 1) / 5001})
    plot_generations(s, lab, agents)
    chk = pd.DataFrame(chk).round(4)
    chk.to_csv(OUT / "contagion_generation_checks.csv", index=False)
    print(chk.to_string())


# ---------------------------------------------------------------- 4. own family vs others

def family(f: pd.DataFrame, agents: pd.DataFrame, n_perm: int = 500) -> None:
    rng = np.random.default_rng(SEED)
    rows, by_vendor = [], []
    for w, (st, en, _, _) in WINDOWS.items():
        for scope in ("general", "all rooms"):
            g = f[(f["ts"] >= st) & (f["ts"] < en) & (f["mentions"].str.len() == 1)].copy()
            if scope == "general":
                g = g[g["room"] == "general"]
            g["r"] = g["mentions"].str[0]
            g = g[(g["r"] != g["name"]) & g["r"].isin(agents.index)]
            names = np.array(sorted(set(g["name"]) | set(g["r"])))
            idx = {n: i for i, n in enumerate(names)}
            s, r = g["name"].map(idx).to_numpy(), g["r"].map(idx).to_numpy()
            v = agents.loc[names, "vendor"].to_numpy()
            base = within(g[["warm", "log_words"]].to_numpy(), [s, r], 30)
            y = base[:, 0] - base[:, 1] * (base[:, 0] @ base[:, 1]) / (base[:, 1] @ base[:, 1])
            pop = np.bincount(r, minlength=len(names)).astype(float)

            def stats(lab):
                own = (lab[s] == lab[r]).astype(float)
                o = within(own[:, None], [s, r], 30)[:, 0]
                same = lab[:, None] == lab[None, :]
                np.fill_diagonal(same, False)
                exp = (same @ pop) / (pop.sum() - pop)
                return (y @ o) / (o @ o), own.mean() - exp[s].mean(), own.mean(), exp[s].mean()

            obs = stats(v)
            null = np.array([stats(rng.permutation(v))[:2] for _ in range(n_perm)])
            pv = [((np.abs(null[:, k] - null[:, k].mean()) >= abs(obs[k] - null[:, k].mean())).sum() + 1) / (n_perm + 1) for k in (0, 1)]
            own = v[s] == v[r]
            rows.append({"window": w, "scope": scope, "msgs": len(g), "warm_own": g["warm"][own].mean(),
                         "warm_other": g["warm"][~own].mean(), "own_effect_adj": obs[0], "p_warm": pv[0],
                         "own_share": obs[2], "expected_share": obs[3], "p_attention": pv[1]})
            if scope == "general":
                for ven in ("Anthropic", "OpenAI", "Google"):
                    k = v[s] == ven
                    same = v[:, None] == v[None, :]
                    np.fill_diagonal(same, False)
                    exp = ((same @ pop) / (pop.sum() - pop))[s][k].mean()
                    if (own & k).sum() >= 30:
                        by_vendor.append({"window": w, "vendor": ven, "own_n": int((own & k).sum()), "other_n": int((~own & k).sum()),
                                          "own_share": own[k].mean(), "expected_share": exp,
                                          "warm_own": g["warm"][own & k].mean(), "warm_other": g["warm"][~own & k].mean()})
    rows, by_vendor = pd.DataFrame(rows).round(3), pd.DataFrame(by_vendor).round(3)
    rows.to_csv(OUT / "family.csv", index=False)
    by_vendor.to_csv(OUT / "family_by_vendor.csv", index=False)
    print("\n== family\n", rows.to_string(), "\n", by_vendor.to_string())


# ---------------------------------------------------------------- 6. reasoning switched on / off

def metric_row(g: pd.DataFrame) -> pd.Series:
    t = {m: ratio(g[n].sum(), g[d].sum(), m) for m, (n, d, _) in METRICS.items()}
    return pd.Series({**t, "warm": 100 * g["warm"].mean()})


def reasoning(f: pd.DataFrame, agents: pd.DataFrame) -> None:
    events = [("V3.2 on", "DeepSeek-V3.2", ("2026-11-11 16:59", "2026-11-18"), ("2026-11-19", "2026-11-25 16:59")),
              ("V4-Pro on", "DeepSeek-V4-Pro", ("2026-11-11 16:59", "2026-11-18"), ("2026-11-19", "2026-11-25 16:59")),
              ("V3.2 off", "DeepSeek-V3.2", ("2026-04-02", "2026-04-24"), ("2026-04-25", "2026-05-22")),
              ("V4-Pro off", "DeepSeek-V4-Pro", ("2026-10-15", "2026-11-06"), ("2026-11-07", "2026-11-18"))]
    rows = []
    for label, target, pre, post in events:
        ch = {}
        for n, g in f.groupby("name"):
            a, b = g[(g["ts"] >= pre[0]) & (g["ts"] < pre[1])], g[(g["ts"] >= post[0]) & (g["ts"] < post[1])]
            if min(len(a), len(b)) < 30 or ("DeepSeek" in n and n != target):
                continue
            ra, rb = metric_row(a), metric_row(b)
            ch[n] = {**{(m, "pre"): ra[m] for m in ra.index}, **{(m, "post"): rb[m] for m in rb.index}, ("n", "pre"): len(a), ("n", "post"): len(b)}
        c = pd.DataFrame(ch).T
        if target not in c.index:
            print(label, "too few messages")
            continue
        for m in [*METRICS, "warm"]:
            tr = np.log if m == "length" else np.sqrt
            diff = tr(c[(m, "post")].astype(float)) - tr(c[(m, "pre")].astype(float))
            ctl = diff.drop(target)
            dev = abs(diff[target] - ctl.median())
            rows.append({"event": label, "metric": m, "n_pre": c.loc[target, ("n", "pre")], "n_post": c.loc[target, ("n", "post")],
                         "pre": c.loc[target, (m, "pre")], "post": c.loc[target, (m, "post")],
                         "controls": len(ctl), "controls_pre": c[(m, "pre")].drop(target).median(), "controls_post": c[(m, "post")].drop(target).median(),
                         "did": diff[target] - ctl.median(),
                         "p": ((np.abs(ctl - ctl.median()) >= dev).sum() + 1) / (len(ctl) + 1)})
    r = pd.DataFrame(rows).round(3)
    r.to_csv(OUT / "reasoning.csv", index=False)
    print("\n== reasoning\n", r.to_string())


# ---------------------------------------------------------------- 7. ageing

def aging(f: pd.DataFrame, agents: pd.DataFrame) -> None:
    rng = np.random.default_rng(SEED)
    f = f.assign(period=f["ts"].dt.strftime("%Y-%m"))
    cells = {}
    for (n, p), g in f.groupby(["name", "period"]):
        if len(g) >= 30:
            cells[(n, p)] = {**metric_row(g), "ts": g["ts"].mean()}
    c = pd.DataFrame(cells).T
    c.index.names = ["name", "period"]
    keep = [m for m in METRICS if m not in ("hedges", "numbers")]
    y = scale(c[list(METRICS)].astype(float))[keep]
    y = y[y.groupby("period")["length"].transform("size") >= 6]
    z = (y - y.groupby("period").transform("mean")) / y.groupby("period").transform("std").replace(0, np.nan)
    z = z.fillna(0)
    # (a) does an agent drift toward the rest of the village?
    dist = {}
    for (n, p), row in y.iterrows():
        o = y.xs(p, level="period").drop(n)
        dist[(n, p)] = np.sqrt((((row - o.mean()) / o.std().clip(lower=.1)) ** 2).mean())
    q = pd.DataFrame({"dist": pd.Series(dist)}).rename_axis(["name", "period"]).reset_index()
    q["age"] = [(c.loc[(n, p), "ts"] - agents.loc[n, "joined"]).days for n, p in zip(q["name"], q["period"])]
    q["ldist"], q["lage"] = np.log(q["dist"]), np.log(q["age"].clip(lower=0) + 7)
    q = q[q.groupby("name")["name"].transform("size") >= 3]
    r = fe_ols(q, "ldist", ["lage"], ["name", "period"], "name").loc["lage"]
    rows = [{"test": "distance to village ~ log age (agent and month FE)", "n": len(q), **r}]
    # (b) is an agent still recognisable after k months?
    keys = list(z.index)
    v = z.to_numpy()
    per = pd.PeriodIndex([k[1] for k in keys], freq="M")
    sim = []
    for i, (n, p) in enumerate(keys):
        for lag in range(1, 13):
            t = str(per[i] + lag)
            if (n, t) not in z.index:
                continue
            cand = [j for j, k in enumerate(keys) if k[1] == t and agents.loc[k[0], "joined"].strftime("%Y-%m") <= t]
            d = np.sqrt(((v[cand] - v[i]) ** 2).mean(axis=1))
            me = [j for j, k in enumerate(cand) if keys[k][0] == n][0]
            sim.append({"lag": lag, "from": p, "to": t, "name": n, "n_cand": len(cand), "rank_pct": (d < d[me]).sum() / (len(cand) - 1), "top1": (d < d[me]).sum() == 0})
    s = pd.DataFrame(sim)
    t = s.groupby("lag").agg(pairs=("top1", "size"), agents=("name", "nunique"), top1=("top1", "mean"),
                             chance=("n_cand", lambda k: (1 / k).mean()), rank_pct=("rank_pct", "mean")).round(3)
    t.to_csv(OUT / "aging_recognition.csv")
    # same agents at every lag, so that the curve is not driven by who survives
    long = s.groupby("name")["lag"].max()
    t2 = s[s["name"].isin(long[long >= 9].index)].groupby("lag").agg(pairs=("top1", "size"), agents=("name", "nunique"),
                                                                     top1=("top1", "mean"), rank_pct=("rank_pct", "mean")).round(3)
    t2.to_csv(OUT / "aging_recognition_long_lived.csv")
    # did the regime change (length instruction 2026-05-22, personal goals from July) break recognition?
    sp = s.assign(regime=np.select([s["to"] <= "2026-05", s["from"] >= "2026-07"], ["both before June 2026", "both from July 2026"], "crossing"),
                  lags=pd.cut(s["lag"], [0, 2, 4, 6, 12], labels=["1-2", "3-4", "5-6", "7-12"]))
    t3 = sp.groupby(["regime", "lags"], observed=True).agg(pairs=("top1", "size"), agents=("name", "nunique"), top1=("top1", "mean"),
                                                           chance=("n_cand", lambda k: (1 / k).mean()), rank_pct=("rank_pct", "mean")).round(3)
    t3.to_csv(OUT / "aging_recognition_by_regime.csv")
    print(t3.to_string())
    # the prompt edit itself: length three weeks before / after
    ed = []
    for n, g in f.groupby("name"):
        a, b = g[(g["ts"] >= "2026-05-01") & (g["ts"] < "2026-05-22")], g[(g["ts"] >= "2026-05-23") & (g["ts"] < "2026-06-13")]
        if min(len(a), len(b)) >= 30:
            ed.append({"model": n, "n_before": len(a), "n_after": len(b), "len_before": metric_row(a)["length"], "len_after": metric_row(b)["length"]})
    ed = pd.DataFrame(ed).round(1)
    ed.to_csv(OUT / "length_instruction.csv", index=False)
    print(ed.to_string())
    # (c) raw monthly metrics for the long-lived agents
    mm = c[[*METRICS, "warm"]].astype(float).round(2)
    mm.to_csv(OUT / "aging_monthly.csv")
    res = pd.DataFrame(rows).round(3)
    res.to_csv(OUT / "aging.csv", index=False)
    print("\n== aging\n", res.to_string(), "\n", t.to_string(), "\nlong-lived\n", t2.to_string())
    print(c["length"].astype(float).unstack().round(0).loc[long[long >= 9].index].to_string())


# ---------------------------------------------------------------- 5. farewells

def farewell(f: pd.DataFrame, agents: pd.DataFrame) -> None:
    last = {"Claude 3.7 Sonnet": "announced", "Gemini 2.5 Pro": "announced", "GPT-5": "announced", "o3": "announced", "Claude Opus 4.1": "announced",
            "Claude Opus 4": "?", "Grok 4": "?", "Gemini 3 Pro": "?", "GPT-4.1": "?"}
    rows = []
    for n in last:
        g = f[f["name"] == n]
        days = sorted(g["day"].unique())
        end, base = days[-3:], days[-13:-3]
        row = {"agent": n, "last_days": f"{end[0]}..{end[-1]}"}
        for tag, ds in (("base", base), ("last", end)):
            own = g[g["day"].isin(ds)]
            about = f[f["day"].isin(ds) & (f["name"] != n) & f["raw"].str.contains(re.escape(n) + r"(?![\w.]*\d)", regex=True)]
            rest = f[f["day"].isin(ds) & (f["name"] != n) & ~f.index.isin(about.index)]
            mr = metric_row(own)
            row |= {f"n_{tag}": len(own), f"warm_{tag}": mr["warm"], f"thanks_{tag}": mr["thanks"], f"len_{tag}": mr["length"], f"I_{tag}": mr["first_person"],
                    f"bye_{tag}": 100 * own["raw"].str.contains(FAREWELL).mean(),
                    f"about_n_{tag}": len(about), f"about_warm_{tag}": 100 * about["warm"].mean(), f"rest_warm_{tag}": 100 * rest["warm"].mean()}
        rows.append(row)
    r = pd.DataFrame(rows).set_index("agent").round(1)
    r.to_csv(OUT / "farewell.csv")
    print("\n== farewell\n", r.T.to_string())


TESTS = {"contagion": contagion, "family": family, "reasoning": reasoning, "aging": aging, "farewell": farewell}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("tests", nargs="*", default=list(TESTS))
    ap.add_argument("--data-dir", type=Path, default=Path("data") / REVISION[:8])
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    pd.set_option("display.width", 250, "display.max_rows", 200, "display.max_columns", 60)
    f, agents = prepare(args.data_dir)
    for t in args.tests:
        TESTS[t](f, agents)


if __name__ == "__main__":
    main()
