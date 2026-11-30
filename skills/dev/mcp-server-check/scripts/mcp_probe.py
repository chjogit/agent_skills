#!/usr/bin/env python3
"""Start an MCP server over stdio, talk to it like a client, and report what would break or cost tokens.

Usage: python mcp_probe.py [--call TOOL '{"arg": "value"}'] [--timeout 10] [--max-list-tokens 2000] -- <server command ...>
  e.g. python mcp_probe.py -- python3 server.py
       python mcp_probe.py --call search '{"q": "kiri"}' -- npx -y some-mcp-server
Session: initialize -> notifications/initialized -> tools/list (and prompts/list, resources/list when offered)
-> an unknown method -> tools/call with an unknown tool -> each --call.
  FAIL  no answer to initialize, or no protocolVersion / serverInfo in it
  FAIL  a line on stdout that is not JSON-RPC (logs must go to stderr, or the client breaks)
  FAIL  the server exits or stops answering during the session
  FAIL  a tool without a valid name (a-z, 0-9, _ - , 64 max), without description, or whose inputSchema is not
        an object schema, or names a 'required' property it does not define
  FAIL  an unknown method or unknown tool does not come back as an error (or isError: true)
  WARN  tools/list costs more than --max-list-tokens (estimated: 4 characters = 1 token); every session pays it
  WARN  a description under 20 characters, or a property without type/description
  WARN  a --call answer over 4,000 estimated tokens, or slower than 2 s
Prints the numbers it judged by. Exit 0 = no FAIL, 1 = FAIL, 2 = usage.
"""
import json
import os
import re
import subprocess
import sys
import threading
import time
import queue

NAME = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def tokens(obj):
    return round(len(json.dumps(obj, ensure_ascii=False)) / 4)


class Client:
    def __init__(self, cmd, timeout):
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True, bufsize=1)
        self.q, self.junk, self.timeout, self.next = queue.Queue(), [], timeout, 0
        threading.Thread(target=self._read, daemon=True).start()
        threading.Thread(target=lambda: [None for _ in self.p.stderr], daemon=True).start()

    def _read(self):
        for line in self.p.stdout:
            if not line.strip():
                continue
            try:
                msg = json.loads(line)
                if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
                    raise ValueError
                self.q.put(msg)
            except ValueError:
                self.junk.append(line.strip()[:80])
        self.q.put(None)

    def send(self, method, params=None, notify=False):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if not notify:
            self.next += 1
            msg["id"] = self.next
        try:
            self.p.stdin.write(json.dumps(msg) + "\n")
            self.p.stdin.flush()
        except (BrokenPipeError, OSError):
            return None, 0
        if notify:
            return None, 0
        start = time.time()
        while True:
            try:
                got = self.q.get(timeout=max(0.1, self.timeout - (time.time() - start)))
            except queue.Empty:
                return None, time.time() - start
            if got is None:
                return None, time.time() - start
            if got.get("id") == msg["id"]:
                return got, time.time() - start

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=3)
        except Exception:
            self.p.kill()


def check_tool(t):
    fails, warns = [], []
    name = t.get("name", "")
    if not NAME.match(name):
        fails.append(f"tool name '{name}' is not [A-Za-z0-9_-]{{1,64}}")
    desc = t.get("description") or ""
    if not desc:
        fails.append(f"{name}: no description (the model picks tools by it)")
    elif len(desc) < 20:
        warns.append(f"{name}: description only {len(desc)} chars")
    s = t.get("inputSchema")
    if not isinstance(s, dict) or s.get("type") != "object":
        fails.append(f"{name}: inputSchema is not an object schema")
        return fails, warns
    props = s.get("properties") or {}
    for r in s.get("required") or []:
        if r not in props:
            fails.append(f"{name}: required '{r}' is not in properties")
    for k, v in props.items():
        if not isinstance(v, dict) or not (v.get("type") or v.get("enum") or v.get("anyOf") or v.get("$ref")):
            warns.append(f"{name}.{k}: no type")
        elif not v.get("description") and len(props) > 1:
            warns.append(f"{name}.{k}: no description")
    return fails, warns


def main():
    args = sys.argv[1:]
    if "--" not in args:
        print(__doc__)
        sys.exit(2)
    cut = args.index("--")
    opts, cmd = args[:cut], args[cut + 1:]
    calls, timeout, max_list = [], 10.0, 2000
    while opts:
        o = opts.pop(0)
        if o == "--call" and len(opts) >= 2:
            calls.append((opts.pop(0), json.loads(opts.pop(0))))
        elif o == "--timeout" and opts:
            timeout = float(opts.pop(0))
        elif o == "--max-list-tokens" and opts:
            max_list = int(opts.pop(0))
        else:
            print(__doc__)
            sys.exit(2)
    if not cmd:
        print(__doc__)
        sys.exit(2)
    fails, warns = [], []
    c = Client(cmd, timeout)
    init, dt = c.send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                     "clientInfo": {"name": "mcp_probe", "version": "1"}})
    if not init or "result" not in init:
        fails.append("no answer to initialize" if not init else f"initialize error: {init.get('error')}")
        report(fails, warns, {}, c)
    res = init["result"]
    info = res.get("serverInfo") or {}
    for k in ("protocolVersion", "serverInfo"):
        if k not in res:
            fails.append(f"initialize result has no {k}")
    caps = res.get("capabilities") or {}
    c.send("notifications/initialized", notify=True)
    nums = {"server": f"{info.get('name', '?')} {info.get('version', '')}".strip(),
            "protocol": res.get("protocolVersion", "?"), "init_ms": round(dt * 1000)}
    lst, _ = c.send("tools/list", {})
    tools = (lst or {}).get("result", {}).get("tools") if lst else None
    if tools is None:
        fails.append("tools/list did not answer with result.tools")
        tools = []
    nums["tools"] = len(tools)
    nums["list_tokens"] = tokens(tools)
    if nums["list_tokens"] > max_list:
        warns.append(f"tools/list is ~{nums['list_tokens']} tokens > {max_list}; shorten descriptions or split tools")
    for t in tools:
        f, w = check_tool(t)
        fails += f
        warns += w
    for cap, method, key in (("prompts", "prompts/list", "prompts"), ("resources", "resources/list", "resources")):
        if cap in caps:
            r, _ = c.send(method, {})
            if not r or key not in r.get("result", {}):
                fails.append(f"{method} offered in capabilities but did not answer")
            else:
                nums[key] = len(r["result"][key])
    r, _ = c.send("no/such_method", {})
    if r is None:
        fails.append("no answer to an unknown method (should be error -32601)")
    elif "error" not in r:
        fails.append("unknown method answered without an error")
    r, _ = c.send("tools/call", {"name": "__probe_missing_tool__", "arguments": {}})
    if r is None:
        fails.append("no answer to tools/call of an unknown tool (crashed or hung?)")
    elif "error" not in r and not r.get("result", {}).get("isError"):
        fails.append("tools/call of an unknown tool did not report an error")
    for name, arguments in calls:
        r, dt = c.send("tools/call", {"name": name, "arguments": arguments})
        if r is None:
            fails.append(f"call {name}: no answer within {timeout:.0f} s")
            continue
        size = tokens(r.get("result", r.get("error")))
        err = "error" in r or r.get("result", {}).get("isError")
        print(f"call {name}: {'error' if err else 'ok'}  ~{size} tokens  {round(dt * 1000)} ms")
        if size > 4000:
            warns.append(f"call {name}: answer ~{size} tokens; return a summary or page it")
        if dt > 2:
            warns.append(f"call {name}: {dt:.1f} s")
    report(fails, warns, nums, c)


def report(fails, warns, nums, c):
    if c.junk:
        fails.append(f"{len(c.junk)} non-JSON-RPC line(s) on stdout, first: {c.junk[0]}")
    if c.p.poll() is not None and c.p.returncode not in (0, None):
        fails.append(f"server exited with {c.p.returncode} during the session")
    c.close()
    print("  ".join(f"{k} {v}" for k, v in nums.items()))
    for m in fails:
        print(f"[FAIL] {m}")
    for m in warns:
        print(f"[WARN] {m}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(fails)} fail, {len(warns)} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
