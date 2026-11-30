"""The same notes MCP server after mcp_probe.py (the 'after' example)."""
import json
import sys

NOTES = {"kiri": "KIRI 로고 시안 2개, 어두운 배경용 포함"}
TOOLS = [
    {"name": "search_notes", "description": "Find notes whose id or text contains the query. Returns matching ids.",
     "inputSchema": {"type": "object", "required": ["query"],
                     "properties": {"query": {"type": "string", "description": "words to look for"}}}},
    {"name": "read_note", "description": "Return the full text of one note by its id (from search_notes).",
     "inputSchema": {"type": "object", "required": ["id"],
                     "properties": {"id": {"type": "string", "description": "note id"}}}},
]


def call(name, args):
    if name == "search_notes":
        q = str(args.get("query", "")).lower()
        hits = [k for k, v in NOTES.items() if q in k or q in v.lower()]
        return {"content": [{"type": "text", "text": ", ".join(hits) or "no match"}], "isError": False}
    if name == "read_note" and args.get("id") in NOTES:
        return {"content": [{"type": "text", "text": NOTES[args["id"]]}], "isError": False}
    return {"content": [{"type": "text", "text": f"unknown tool or note: {name} {args}"}], "isError": True}


print("notes server ready", file=sys.stderr)  # logs go to stderr
for line in sys.stdin:
    try:
        msg = json.loads(line)
    except json.JSONDecodeError:
        print(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}), flush=True)
        continue
    method, mid = msg.get("method"), msg.get("id")
    if mid is None:
        continue  # notifications get no answer
    if method == "initialize":
        reply = {"result": {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}},
                            "serverInfo": {"name": "notes", "version": "1.0.0"}}}
    elif method == "tools/list":
        reply = {"result": {"tools": TOOLS}}
    elif method == "tools/call":
        p = msg.get("params") or {}
        reply = {"result": call(p.get("name"), p.get("arguments") or {})}
    else:
        reply = {"error": {"code": -32601, "message": f"unknown method {method}"}}
    print(json.dumps({"jsonrpc": "2.0", "id": mid, **reply}, ensure_ascii=False), flush=True)
