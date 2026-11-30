"""A notes MCP server as first written (the 'before' example)."""
import json
import sys

NOTES = {"kiri": "KIRI 로고 시안 2개, 어두운 배경용 포함"}
TOOLS = [
    {"name": "Search Notes", "description": "search",
     "inputSchema": {"properties": {"q": {}}, "required": ["query"]}},
    {"name": "read_note", "inputSchema": {"type": "object", "properties": {"id": {"type": "string"}}}},
]

print("notes server started")  # a log line on stdout
for line in sys.stdin:
    msg = json.loads(line)
    method, mid = msg.get("method"), msg.get("id")
    if method == "initialize":
        result = {"capabilities": {"tools": {}}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        p = msg["params"]
        result = {"content": [{"type": "text", "text": NOTES[p["arguments"]["id"]]}]}
    else:
        continue  # unknown methods get no answer
    print(json.dumps({"jsonrpc": "2.0", "id": mid, "result": result}), flush=True)
