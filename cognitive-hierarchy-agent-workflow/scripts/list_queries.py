"""usage: python3 -I list_queries.py <transcript.jsonl>  -- lists the search queries and paper ids this session already sent"""
import json, sys

def walk(o, out):
    if isinstance(o, dict):
        if o.get("type") == "tool_use" and "Firecrawl" in str(o.get("name", "")):
            inp = o.get("input", {}) or {}
            name = o["name"].split("__")[-1]
            key = inp.get("query") or inp.get("paperId") or inp.get("id") or inp.get("url") or ""
            if not key and isinstance(inp.get("urls"), list):
                key = " | ".join(inp["urls"])[:600]
            if not key and isinstance(inp.get("operations"), list):
                key = " | ".join(str(op.get("url") or op.get("input", {}).get("url", "")) for op in inp["operations"])[:900]
            out.append((name, str(key)[:900]))
        for v in o.values():
            walk(v, out)
    elif isinstance(o, list):
        for v in o:
            walk(v, out)

out = []
with open(sys.argv[1], encoding="utf-8") as fh:
    for line in fh:
        try:
            walk(json.loads(line), out)
        except Exception:
            pass
seen = set()
for name, key in out:
    if (name, key) in seen:
        continue
    seen.add((name, key))
    print(f"{name:32} {key}")
