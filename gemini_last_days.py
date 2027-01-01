"""Gemini 2.5 Pro's reasoning summaries, actions and messages from the raw logs (main-village/llm_calls).

For other agents see farewell_memory.py.

python gemini_last_days.py 2026-11-10 20:38 20:46   # everything it produced in these minutes (UTC)
python gemini_last_days.py 2026-11-18 --memory      # does it remember the shutdown: first prompt of the day and its own texts
"""
import io, json, re, sys
import pandas as pd
import zstandard
from huggingface_hub import hf_hub_download

REV = "2982fb538342da3cd5636b2ecef92fce6c8a94ec"
REPO = "aidigestorg/ai-village"
NEWS = re.compile(r"deprecation notice|deprecations page|being terminated|Deprecation Scare|being unwritten", re.I)


def get(name):
    return hf_hub_download(REPO, f"main-village/{name}", repo_type="dataset", revision=REV)


def calls(day):
    agents = pd.read_json(get("agents.jsonl.gz"), lines=True)
    gid = agents.loc[agents.name == "Gemini 2.5 Pro", "id"].iloc[0]
    rows = []
    with open(get(f"llm_calls/{day}.jsonl.zst"), "rb") as f:
        for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f), encoding="utf8"):
            if gid in line and (r := json.loads(line))["agent_id"] == gid:
                rows.append(r)
    return sorted(rows, key=lambda r: r["created_at"])


def parts(call):
    out = call["output"]
    for cand in (out.get("candidates") or []) if isinstance(out, dict) else []:
        for p in (cand.get("content") or {}).get("parts") or []:
            if p.get("text"):
                yield ("thought" if p.get("thought") else "text"), p["text"]
            if p.get("functionCall"):
                yield "action", json.dumps(p["functionCall"], ensure_ascii=False)


if __name__ == "__main__":
    day, rest = sys.argv[1], sys.argv[2:]
    rows = calls(day)
    print(f"{day}: {len(rows)} calls")
    if rest == ["--memory"]:
        first = json.dumps(rows[0]["input"], ensure_ascii=False)
        print("in the first prompt of the day:", [first[max(0, m.start() - 150):m.end() + 150] for m in NEWS.finditer(first)][:2])
        hits = [r["created_at"] for r in rows for k, s in parts(r) if k == "text" and NEWS.search(s)]
        print("in its own texts:", len(hits), "last:", hits[-1:] or "none")
    else:
        start, end = rest or ("00:00", "24:00")
        for r in rows:
            if start <= r["created_at"][11:16] < end:
                print("\n==", r["created_at"][11:19])
                for kind, s in parts(r):
                    print(f"[{kind}] {s}")
