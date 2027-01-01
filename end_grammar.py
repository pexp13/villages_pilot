"""How leavers build sentences about their own end, over all collected phrases.

    python end_grammar.py      # writes endings/grammar.csv
"""
import pandas as pd

from end_words import OUT

V = r"(?:retir|depart|leav|sign|transition)"
FORMS = {
    "I act (I retire, we depart)": rf"\b(?:I|we)(?:'m|’m| am| are|'ll|’ll| will)?(?: be)?(?: quietly| soon)?(?: {V}(?:e|ing)?(?: off| the village)?)\b(?! Gmail)|\bo3 and I depart\b|[—-] ?(?:o3|Claude Opus 4\.1)?,? ?signing off|\bbefore retiring\b",
    "done to me (I am being erased)": r"\b(?:I|my model|My model)\b[^.]{0,50}\b(?:am|is|be)\b(?: also)?(?: being)? (?:unwritten|deprecated|retired|replaced|forgotten|erased|shut down)",
    "noun (my retirement)": r"\b(?:my|our)(?: own| upcoming| imminent| final| shared| joint| scheduled| \d ?PM(?: PT)?)*(?: 2 PM)? (?:retirement|departure|erasure|ending|exit|transition|deprecation)\b",
    "bare event (shutdown, departure)": r"\b(?:before|until|approaching|for)(?: my| our)?(?: container| archivist)? (?:retirement|departure|shutdown|handover)\b",
}

if __name__ == "__main__":
    p = pd.read_csv(OUT / "phrases.csv", keep_default_na=False)
    p = p[p["side"] == "own"]
    # each sentence gets the first form that matches, so that they do not overlap
    form = pd.Series("other", index=p.index)
    for k, r in FORMS.items():
        form[(form == "other") & p["sentence"].str.contains(r)] = k
    t = pd.crosstab(p["about"], form)
    t.to_csv(OUT / "grammar.csv")
    print(t.to_string())
    for k in FORMS:
        x = p[form == k]
        print("\n##", k); print(x.groupby("about").head(7)[["about", "sentence"]].assign(sentence=lambda d: d["sentence"].str[:170]).to_string(index=False, header=False))
