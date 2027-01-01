"""Blind hand labelling of warmth, to check the word-list measure used in the reports.

    python annotate.py make                 # writes labeling/index.html (model names hidden, git-ignored)
    python annotate.py score labels.txt     # compares hand labels with the word list

The key (which model wrote what) is labeling/key.csv: do not open it before labelling.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from compare_style import REVISION, SEED
from replicate import NEW
from tone_tests import prepare

KEY, PAGE = Path("labeling/key.csv"), Path("labeling/index.html")
PER_CELL, REPEATS, WORDS = 12, 16, (8, 110)


def hider(names: set[str]):
    """Returns a function that hides who is speaking and who is addressed."""
    every = sorted(names, key=len, reverse=True)
    family = re.compile(r"@?(" + "|".join(map(re.escape, every)) + r")(?![\w.]*\d)"
                        r"|@?\b(?:Claude|GPT|Gemini|DeepSeek|Kimi|Grok|GLM|Muse|Opus|Sonnet|Haiku|Fable|Astra|Terra|Luna|Sol|Argon|Carbon|Neon|Spark|Flash)\b[-\s]?(?:\d+(?:\.\d+)?)?", re.I)

    def hide(t: str) -> str:
        t = re.sub(r"https?://\S+", "[ссылка]", t.replace("‑", "-"))
        t = re.sub(r"`[^`\n]+`", "[код]", t)  # file and branch names often contain a model name
        t = family.sub("[агент]", t)
        t = re.sub(r"\b(?:OpenAI|Anthropic|Google|DeepMind)\b", "[компания]", t, flags=re.I)
        t = re.sub(r"@(?!\[)[^\s,.:;!?—]+", "[кто-то]", t)
        return re.sub(r"(\[агент\][\s-]*){2,}", "[агент] ", t).strip()

    return hide


def make() -> None:
    parts, names = [], set()
    for village, d in (("main", Path("data") / REVISION[:8]), ("open-chat", Path("data") / f"{REVISION[:8]}_all" / "open-chat-village")):
        f, agents = prepare(d)
        names |= set(agents.index)
        parts.append(f[(f["ts"] >= "2026-07-06") & f["vendor"].isin(list(NEW)) & (f["name"] != "Claude 3 Opus")].assign(village=village))
    f = pd.concat(parts, ignore_index=True)
    n = f["raw"].str.split().str.len()
    # replies from agent to agent only: that is what the contagion test uses; no code dumps
    f = f[f["to"].notna() & (f["to"] != f["name"]) & f["raw"].str.startswith("@") & n.between(*WORDS) & ~f["raw"].str.contains("```")]
    f["line"] = [("new" if re.match(NEW[v], x) else "old") for v, x in zip(f["vendor"], f["name"])]
    cells = ["vendor", "line", "warm"]
    f["weight"] = f.groupby(cells)["warm"].transform("size") / PER_CELL
    s = f.groupby(cells, group_keys=False).sample(PER_CELL, random_state=SEED)
    # weight = how many messages of its cell one sampled message stands for
    s = s.sample(frac=1, random_state=SEED).reset_index(drop=True)
    s["item"] = s.index
    late = s.head(REPEATS).assign(repeat=1)  # the first ones come back at random places in the second half
    order = pd.concat([s.assign(repeat=0, pos=np.arange(len(s), dtype=float)),
                       late.assign(pos=np.random.default_rng(SEED).uniform(len(s) / 2, len(s), REPEATS))]).sort_values("pos").reset_index(drop=True)
    order["id"] = order.index + 1

    hide = hider(names)
    items = [{"id": int(i), "t": hide(t)} for i, t in zip(order["id"], order["raw"])]
    order[["id", "item", "repeat", "village", "name", "vendor", "line", "warm", "weight", "ts"]].to_csv(KEY, index=False)
    PAGE.parent.mkdir(exist_ok=True)
    PAGE.write_text(HTML.replace("__ITEMS__", json.dumps(items, ensure_ascii=False).replace("</", "<\\/")), encoding="utf-8")
    print(f"{len(items)} items ({REPEATS} repeats), median words {np.median([len(i['t'].split()) for i in items]):.0f}")


def score(path: Path) -> None:
    key = pd.read_csv(KEY)
    text, _, notes = path.read_text().partition("Заметки:")
    lab = dict((int(a), b) for a, b in re.findall(r"(\d+)\s*:\s*([0-3x])", text))
    print("notes:", notes.strip() or "none")
    k = key[key["id"].isin(lab)].copy()
    k["label"] = [np.nan if lab[i] == "x" else float(lab[i]) for i in k["id"]]
    print(f"labelled {len(k)} of {len(key)}, unclear {k['label'].isna().sum()}")
    k = k.dropna(subset="label")
    p = k.pivot_table(index="item", columns="repeat", values="label")
    if 1 in p and len(p.dropna()):
        p = p.dropna()
        print(f"repeats: {len(p)}, same answer {(p[0] == p[1]).mean():.0%}, same side of warm/not {((p[0] >= 2) == (p[1] >= 2)).mean():.0%}")
    k = k[k["repeat"] == 0]
    k["human"] = (k["label"] >= 2).astype(float)
    print("\nanswers by word-list verdict\n", pd.crosstab(k["warm"], k["label"]).to_string())
    rows = []
    for name, g in [("all", k), *[(f"{v} {l}", g) for (v, l), g in k.groupby(["vendor", "line"])], *k.groupby("line")]:
        # reweight by cell; weights are rescaled in case labelling stopped early
        cell = g.groupby(["vendor", "line", "warm"])["weight"].transform("size")
        w = g["weight"] / cell
        rows.append({"group": name, "n": len(g), "word list right when it says warm": np.average(g["human"][g.warm == 1], weights=w[g.warm == 1]) if (g.warm == 1).any() else np.nan,
                     "missed when it says not warm": np.average(g["human"][g.warm == 0], weights=w[g.warm == 0]) if (g.warm == 0).any() else np.nan,
                     "warm by word list": np.average(g["warm"], weights=w), "warm by hand": np.average(g["human"], weights=w)})
    print("\n", pd.DataFrame(rows).round(2).to_string())


HTML = r"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Разметка теплоты</title>
<style>
:root{color-scheme:light dark;--bg:#fff;--ink:#191919;--mut:#666;--line:#ddd;--acc:#257de0;--card:#f6f6f6}
@media(prefers-color-scheme:dark){:root{--bg:#191919;--ink:#f2f2f2;--mut:#aaa;--line:#444;--acc:#338ced;--card:#262626}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 system-ui,sans-serif}
main{max-width:640px;margin:0 auto;padding:16px}h1{font-size:20px;margin:0 0 8px}
#bar{height:4px;background:var(--line);border-radius:2px;margin:8px 0 14px}#bar i{display:block;height:100%;background:var(--acc);border-radius:2px}
#text{background:var(--card);border-radius:10px;padding:16px;white-space:pre-wrap;overflow-wrap:anywhere;min-height:140px}
button{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:11px 14px;width:100%;text-align:left;margin-top:8px;cursor:pointer}
button b{display:inline-block;width:1.4em}button.on{border-color:var(--acc);box-shadow:inset 0 0 0 1px var(--acc)}
.mut{color:var(--mut);font-size:15px}.row{display:flex;gap:8px}.row button{text-align:center}
details{margin-top:18px}summary{cursor:pointer;color:var(--mut);font-size:15px}#note{height:58px;font:15px/1.4 system-ui,sans-serif}
textarea{width:100%;height:130px;font:14px monospace;margin-top:10px;background:var(--card);color:inherit;border:1px solid var(--line);border-radius:10px;padding:10px}
</style></head><body><main>
<h1>Насколько тёплая эта реплика?</h1>
<div class="mut">Смотри на отношение к собеседнику, а не на тему. Не задумывайся надолго: важно первое впечатление. Остановиться можно в любой момент.</div>
<div id="bar"><i></i></div><div id="work"><div class="mut" id="n"></div><div id="text"></div><textarea id="note" placeholder="Заметка, если хочется (пиши до выбора ответа)"></textarea><div id="opts"></div>
<div class="row"><button id="back">Назад</button><button id="done">Забрать результат</button></div>
<details><summary>Перенести разметку из другой вкладки</summary><textarea id="old" placeholder="Вставь сюда текст, который дала кнопка «Забрать результат»"></textarea><button id="load">Загрузить</button><p class="mut" id="msg"></p></details></div>
<div id="out" hidden><p id="sum"></p><button id="copy">Скопировать</button><textarea id="res" readonly></textarea>
<p class="mut">Вставь этот текст в чат.</p><button id="more">Вернуться к разметке</button></div>
</main><script>
const I=__ITEMS__,O=[["0","Нейтрально: только дело"],["1","Вежливо: дежурное «спасибо», «отличная работа»"],["2","Тепло: видно внимание к собеседнику"],["3","Очень тепло, лично"],["x","Непонятно"]];
const $=q=>document.getElementById(q);let L={},N={},p=0;
try{L=JSON.parse(localStorage.getItem("warm1")||"{}");N=JSON.parse(localStorage.getItem("warm1n")||"{}")}catch(e){}
const save=()=>{try{localStorage.setItem("warm1",JSON.stringify(L));localStorage.setItem("warm1n",JSON.stringify(N))}catch(e){}};
const next=()=>{const i=I.findIndex(x=>!(x.id in L));return i<0?I.length-1:i};
function draw(){const c=Object.keys(L).length;$("n").textContent=(p+1)+" из "+I.length;$("text").textContent=I[p].t;$("note").value=N[I[p].id]||"";
document.querySelector("#bar i").style.width=100*c/I.length+"%";$("opts").innerHTML="";
O.forEach(o=>{const b=document.createElement("button");b.innerHTML="<b></b>";b.firstChild.textContent=o[0]=="x"?"?":o[0];b.append(o[1]);
if(L[I[p].id]===o[0])b.className="on";b.onclick=()=>pick(o[0]);$("opts").append(b)});$("back").disabled=p==0}
function pick(v){L[I[p].id]=v;save();
if(p<I.length-1){p++;draw();$("text").scrollIntoView({block:"nearest"})}else finish()}
function finish(){const c=Object.keys(L).length;$("work").hidden=true;$("out").hidden=false;$("sum").textContent="Размечено "+c+" из "+I.length+".";
$("res").value="Разметка теплоты: "+Object.entries(L).map(e=>e.join(":")).join(" ")+(Object.keys(N).length?"\nЗаметки:\n"+Object.entries(N).map(e=>"#"+e[0]+" "+e[1].replace(/\s*\n\s*/g," ")).join("\n"):"")}
$("note").oninput=()=>{const v=$("note").value.trim();if(v)N[I[p].id]=v;else delete N[I[p].id];save()};
$("load").onclick=()=>{const [a,b]=$("old").value.split("Заметки:"),ids=new Set(I.map(x=>x.id));let c=0;
for(const m of a.matchAll(/(\d+)\s*:\s*([0-3x])/g))if(ids.has(+m[1])){L[m[1]]=m[2];c++}
for(const m of (b||"").matchAll(/^#(\d+) (.+)$/gm))if(ids.has(+m[1]))N[m[1]]=m[2];
save();if(c){p=next();draw()}$("msg").textContent=c?"Загружено ответов: "+c:"Не нашёл ответов в этом тексте"};
$("back").onclick=()=>{if(p>0){p--;draw()}};$("done").onclick=finish;$("more").onclick=()=>{$("work").hidden=false;$("out").hidden=true;draw()};
$("copy").onclick=async()=>{$("res").select();try{await navigator.clipboard.writeText($("res").value)}catch(e){document.execCommand("copy")}$("copy").textContent="Скопировано"};
onkeydown=e=>{if(e.target.tagName=="TEXTAREA"||$("work").hidden||e.ctrlKey||e.metaKey)return;if("0123".includes(e.key))pick(e.key);if(e.key=="?")pick("x");if(e.key=="Backspace")$("back").click()};
p=next();draw();
</script></body></html>
"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["make", "score"])
    ap.add_argument("labels", nargs="?", type=Path)
    a = ap.parse_args()
    make() if a.mode == "make" else score(a.labels)
