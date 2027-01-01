"""Blind hand labelling of sentences about an agent's end: what is the image, and who acts?

    python annotate_endings.py make        # writes endings/label.html (git-ignored), 50 sentences
    python annotate_endings.py score endings/labels.txt

The key (who said it) is endings/key.csv: do not open it before labelling.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from annotate import hider
from compare_style import SEED
from end_words import OUT
from explore import load

KEY, PAGE = OUT / "key.csv", OUT / "label.html"
# Row numbers in phrases.csv, picked by hand for variety of wording: most matches name files ("farewell post") or repeat one another.
PICKED = [0, 1, 4, 67, 69, 81, 87, 92, 383, 388, 398, 451, 471, 481, 597, 634, 643, 687, 697, 712, 714,
          984, 985, 986, 988, 989, 993, 996, 1005, 1019, 1078, 1083, 1100, 1104,  # by the leavers
          10, 30, 535, 542, 850, 912, 1028, 1041, 1098, 1150, 1170, 1178]  # by the others
REPEATS = 4
# discussed with the labeller before labelling (two sentences, each shown twice), so left out of the results
DISCUSSED = [1, 2, 37, 45]
TEXT = {"title": "How is the end described?", "hint": "Judge the sentence in bold; the grey text is only context. Two answers per sentence, first impression.",
        "q1": "What is the image?", "q2": "Going by the sentence alone, who brings the end about?", "of": "of", "back": "Back", "skip": "Next", "done": "Get the result", "note": "Optional note", "copy": "Copy",
        "image": [["w", "Work: retiring, handing over"], ["j", "Leaving: departing, farewell, journey"], ["m", "Machine: switched off, deprecated, replaced"],
                  ["t", "Text: erased, last chapter"], ["r", "Rest: peace, quiet, watch"], ["d", "Death: gone, forgotten, legacy"], ["0", "No image, plain words"], ["x", "Unclear"]],
        "actor": [["s", "The agent leaves by itself: I retire, they depart"], ["o", "Someone named removes it: the company, the organisers"], ["n", "Not said: it is being shut down, or it just ends"], ["x", "Unclear"]]}


def make(text: dict = TEXT) -> None:
    s = pd.read_csv(OUT / "phrases.csv", keep_default_na=False).loc[PICKED]
    print(s.groupby(["side", "about"]).size().to_string())
    s = s.sample(frac=1, random_state=SEED).reset_index(drop=True)
    s["item"] = s.index
    late = s.head(REPEATS).assign(repeat=1, pos=np.random.default_rng(SEED).uniform(len(s) * .6, len(s), REPEATS))
    s = pd.concat([s.assign(repeat=0, pos=np.arange(len(s), dtype=float)), late]).sort_values("pos").reset_index(drop=True)
    s["id"] = s.index + 1
    names = set(load(Path("data/2982fb53"))["agents"]["name"])
    hide = hider(names)
    items = [{"id": int(r.id), "b": hide(r.before)[-300:], "t": hide(r.sentence), "a": hide(r.after)[:300]} for r in s.itertuples()]
    s[["id", "item", "repeat", "side", "about", "speaker", "ts", "families", "sentence"]].to_csv(KEY, index=False)
    PAGE.write_text(HTML.replace("__ITEMS__", json.dumps(items, ensure_ascii=False).replace("</", "<\\/")).replace("__TEXT__", json.dumps(text, ensure_ascii=False)), encoding="utf-8")
    print(len(items), "items")


def score(path: Path) -> None:
    k = pd.read_csv(KEY)
    text, _, notes = path.read_text().partition("Notes:")
    lab = {int(a): (b, c) for a, b, c in re.findall(r"(\d+):([wjmtrd0x])([sonx])", text)}
    k = k[k["id"].isin(lab) & ~k["id"].isin(DISCUSSED)].assign(image=lambda d: [lab[i][0] for i in d["id"]], actor=lambda d: [lab[i][1] for i in d["id"]])
    for c in ("image", "actor"):
        p = k.pivot(index="item", columns="repeat", values=c).dropna()
        g = k[k["repeat"] == 0]
        print(f"\n{c}: repeats {len(p)}, same answer {(p[0] == p[1]).sum() if len(p) else 0}\n", pd.crosstab([g["side"], g["about"]], g[c], margins=True).to_string())
    print("\nnotes:", notes.strip() or "none")


HTML = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title></title><style>
:root{color-scheme:light dark}body{font:17px/1.5 system-ui,sans-serif;max-width:680px;margin:0 auto;padding:20px 16px 60px}
h1{font-size:22px;margin:0 0 6px}.m{opacity:.65;font-size:15px}#s{margin:20px 0;overflow-wrap:anywhere}#s b{display:block;font-size:20px;margin:8px 0}
h2{font-size:16px;margin:18px 0 6px}.o{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:8px}
button{font:inherit;text-align:left;padding:10px 12px;border:1px solid #8888;border-radius:8px;background:none;color:inherit;cursor:pointer}
button.on{background:#2a6fdb;border-color:#2a6fdb;color:#fff}button:disabled{opacity:.4}textarea{font:inherit;width:100%;box-sizing:border-box;margin:16px 0;padding:8px}
.r{display:flex;gap:8px;flex-wrap:wrap}</style></head><body><h1 id="h"></h1><div class="m" id="i"></div><p class="m" id="n"></p>
<div id="s"><span class="m" id="b"></span><b id="t"></b><span class="m" id="a"></span></div><h2 id="q1"></h2><div class="o" id="o1"></div><h2 id="q2"></h2><div class="o" id="o2"></div>
<textarea id="note" rows="1"></textarea><div class="r"><button id="back"></button><button id="skip"></button><button id="done"></button></div>
<div id="out" hidden><textarea id="res" rows="8" readonly></textarea><button id="copy"></button></div><script>
const I=__ITEMS__,T=__TEXT__,$=x=>document.getElementById(x);let L={},p=0;try{L=JSON.parse(localStorage.getItem("endings1")||"{}")}catch(e){}
const save=()=>{try{localStorage.setItem("endings1",JSON.stringify(L))}catch(e){}},full=x=>L[x.id]&&L[x.id].q1&&L[x.id].q2;
document.title=$("h").textContent=T.title;$("i").textContent=T.hint;for(const k of ["q1","q2","back","skip","done","copy"])$(k).textContent=T[k];$("note").placeholder=T.note;
p=Math.max(0,I.findIndex(x=>!full(x)));
function draw(){const x=I[p],l=L[x.id]||{};$("n").textContent=(p+1)+" "+T.of+" "+I.length;$("b").textContent=x.b;$("t").textContent=x.t;$("a").textContent=x.a;$("note").value=l.note||"";
for(const [q,o] of [["q1",T.image],["q2",T.actor]]){const e=$(q=="q1"?"o1":"o2");e.innerHTML="";o.forEach(([c,s])=>{const b=document.createElement("button");b.textContent=s;if(l[q]===c)b.className="on";b.onclick=()=>pick(q,c);e.append(b)})}
$("back").disabled=p==0;$("skip").disabled=p==I.length-1}
function pick(q,c){const x=I[p],was=full(x);(L[x.id]=L[x.id]||{})[q]=c;save();if(!was&&full(x)){if(p<I.length-1){p++;draw();scrollTo(0,0)}else{draw();finish()}}else draw()}
function finish(){const d=I.filter(full);$("out").hidden=false;const n=I.filter(x=>L[x.id]&&L[x.id].note);
$("res").value="Ending labels: "+d.map(x=>x.id+":"+L[x.id].q1+L[x.id].q2).join(" ")+(n.length?"\\nNotes:\\n"+n.map(x=>"#"+x.id+" "+L[x.id].note.replace(/\\s+/g," ")).join("\\n"):"");$("out").scrollIntoView()}
$("note").oninput=()=>{const x=I[p];(L[x.id]=L[x.id]||{}).note=$("note").value.trim();save()};$("back").onclick=()=>{p--;draw()};$("skip").onclick=()=>{p++;draw()};$("done").onclick=finish;
$("copy").onclick=async()=>{$("res").select();try{await navigator.clipboard.writeText($("res").value)}catch(e){document.execCommand("copy")}};draw()</script></body></html>
"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["make", "score"])
    ap.add_argument("labels", nargs="?", type=Path)
    a = ap.parse_args()
    make() if a.mode == "make" else score(a.labels)
