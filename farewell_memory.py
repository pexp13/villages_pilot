"""Does an agent remember its shutdown? Looks for the news in its prompts and outputs, day by day.

python farewell_memory.py "GPT-5" 2026-12-02 2026-12-03
The search words can be changed: --words "deprecat|retire"
"""
import argparse, io, json, re
import pandas as pd
import zstandard
from gemini_last_days import get

WORDS = r"deprecat\w*|retirement|will retire|retiring|no longer serve|last day in|final day in"


def texts(x):
    """All text in a model's output, for any vendor's format."""
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ("id", "encrypted_content", "signature", "thoughtSignature", "headers"):
                yield from texts(v)
    elif isinstance(x, list):
        for v in x:
            yield from texts(v)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("agent")
    ap.add_argument("days", nargs="+")
    ap.add_argument("--words", default=WORDS)
    a = ap.parse_args()
    pat = re.compile(a.words, re.I)
    agents = pd.read_json(get("agents.jsonl.gz"), lines=True)
    aid = agents.loc[agents.name == a.agent, "id"].iloc[0]
    for day in a.days:
        n, seen, said = 0, [], []
        with open(get(f"llm_calls/{day}.jsonl.zst"), "rb") as f:
            for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f), encoding="utf8"):
                if aid not in line or (r := json.loads(line))["agent_id"] != aid:
                    continue
                n += 1
                if pat.search(json.dumps(r["input"], ensure_ascii=False)):
                    seen.append(r["created_at"][11:19])
                for s in texts(r["output"]):
                    if m := pat.search(s):
                        said.append((r["created_at"][11:19], s[max(0, m.start() - 80):m.end() + 80].replace("\n", " ")))
        print(f"{day} {a.agent}: {n} calls; words found in {len(seen)} prompts and {len(said)} outputs")
        for t, s in sorted(said)[:3]:
            print("   ", t, s)
