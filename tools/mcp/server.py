#!/usr/bin/env python3
"""MCP server for this skill repo. Standard library only, stdio transport (newline-delimited JSON-RPC 2.0).

Register (Claude Code):  claude mcp add agent-skills -- python3 /path/to/agent_skills/tools/mcp/server.py
Register (JSON config):  {"mcpServers": {"agent-skills": {"command": "python3", "args": ["<repo>/tools/mcp/server.py"]}}}

Tools (the client calls these; each answer is short so it costs few tokens):
  route_request  {request}                 split a request into parts, pick a skill and its commands per part
  list_skills    {}                         every skill with its one-line use
  get_skill      {name}                     one skill's fixed rules, steps and check commands
  run_check      {skill, script, args[]}    run one of that skill's scripts/*.py (no shell), return exit + output tail
Prompts (shown as slash commands in clients that support MCP prompts):
  route          {request}                  the request rewritten as a step list with a skill and command per step
  <skill name>   {task}                     the task wrapped with that skill's fixed rules, steps and checks
Test without a client:  python3 tools/mcp/server.py --selftest
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import route  # noqa: E402  (tools/route.py)

PROTOCOL = "2025-06-18"
MAX_OUT = 60

TOOLS = [
    {"name": "route_request",
     "description": "Split a user request into parts and pick the matching skill and exact commands for each part.",
     "inputSchema": {"type": "object", "properties": {"request": {"type": "string"}}, "required": ["request"]},
     "annotations": {"readOnlyHint": True}},
    {"name": "list_skills", "description": "List every skill in the repo with its one-line use.",
     "inputSchema": {"type": "object", "properties": {}}, "annotations": {"readOnlyHint": True}},
    {"name": "get_skill", "description": "One skill's fixed rules, procedure steps and check commands.",
     "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]},
     "annotations": {"readOnlyHint": True}},
    {"name": "run_check",
     "description": "Run one Python script from a skill's scripts/ folder with the given arguments (no shell). "
                    "Returns the exit code and the last lines of output.",
     "inputSchema": {"type": "object", "properties": {
         "skill": {"type": "string", "description": "skill name, e.g. logo-design-studio"},
         "script": {"type": "string", "description": "file name, e.g. logo_check.py"},
         "args": {"type": "array", "items": {"type": "string"}, "description": "arguments, one per item"},
         "cwd": {"type": "string", "description": "working folder; default the skill folder"}},
         "required": ["skill", "script"]},
     "annotations": {"readOnlyHint": False, "destructiveHint": False}},
]


def skills_by_name():
    return {s["name"]: s for s in route.load()}


def skill_text(s):
    lines = [f"{s['name']}  ({s['path']}/SKILL.md)", f"고정할 것: {s['fixed']}"]
    lines += [f"{i}. {st}" for i, st in enumerate(s["steps"], 1)]
    lines += [f"$ {c['cmd']}" + (f"   # {c['note']}" if c["note"] else "") for c in s["commands"]]
    return "\n".join(lines)


def plan_text(plan):
    out = []
    for i, p in enumerate(plan, 1):
        if not p["skill"]:
            out.append(f"{i}. {p['part']}\n   (no matching skill: do it directly)")
            continue
        cmds = "\n".join(f"   $ {c['cmd']}" for c in p["commands"]) or "   (no check command)"
        out.append(f"{i}. {p['part']}\n   skill: {p['skill']} ({p['path']}/SKILL.md)\n"
                   f"   keep fixed: {p['fixed']}\n{cmds}")
    return "\n".join(out)


def run_check(skill, script, args=None, cwd=None):
    s = skills_by_name().get(skill)
    if not s:
        return f"no skill '{skill}'", True
    sdir = os.path.join(route.ROOT, s["path"], "scripts")
    allowed = sorted(f for f in os.listdir(sdir) if f.endswith(".py")) if os.path.isdir(sdir) else []
    if script not in allowed:
        return f"'{script}' is not one of {skill}'s scripts: {', '.join(allowed) or 'none'}", True
    if not all(isinstance(a, str) for a in (args or [])):
        return "args must be strings", True
    work = cwd or os.path.join(route.ROOT, s["path"])
    try:
        r = subprocess.run([sys.executable, os.path.join(sdir, script), *(args or [])], cwd=work,
                           capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return "timed out after 300 s", True
    out = (r.stdout + r.stderr).strip().splitlines()
    cut = len(out) - MAX_OUT
    body = ([f"... {cut} earlier lines cut"] if cut > 0 else []) + out[-MAX_OUT:]
    return f"exit {r.returncode}\n" + "\n".join(body), False


def call_tool(name, a):
    if name == "route_request":
        plan = route.route(a.get("request", ""))
        return plan_text(plan), False, plan
    if name == "list_skills":
        return "\n".join(f"{s['name']}: {s['description'][:120]}" for s in route.load()), False, None
    if name == "get_skill":
        s = skills_by_name().get(a.get("name", ""))
        return (skill_text(s), False, None) if s else (f"no skill '{a.get('name')}'", True, None)
    if name == "run_check":
        text, err = run_check(a.get("skill", ""), a.get("script", ""), a.get("args"), a.get("cwd"))
        return text, err, None
    raise KeyError(name)


def prompts():
    out = [{"name": "route", "description": "Rewrite a request as steps, each with a skill and its commands",
            "arguments": [{"name": "request", "required": True}]}]
    for s in route.load():
        out.append({"name": s["name"], "description": s["description"][:200],
                    "arguments": [{"name": "task", "description": "what to do", "required": True}]})
    return out


def get_prompt(name, a):
    if name == "route":
        req = a.get("request", "")
        body = (f"요청: {req}\n\n아래 순서로 한다. 단계마다 그 스킬의 고정할 것을 지키고, 명령이 exit 0이어야 다음 단계로 간다.\n\n"
                + plan_text(route.route(req)))
    else:
        s = skills_by_name().get(name)
        if not s:
            raise KeyError(name)
        body = (f"작업: {a.get('task', '')}\n\n{s['path']}/SKILL.md 스킬로 한다. 시작 전에 SKILL.md를 읽는다.\n"
                + skill_text(s) + "\n\n끝나기 전에 위 명령을 돌려 결과를 붙인다.")
    return {"description": name, "messages": [{"role": "user", "content": {"type": "text", "text": body}}]}


def handle(msg):
    mid, method, p = msg.get("id"), msg.get("method"), msg.get("params") or {}
    if mid is None:
        return None  # notification (e.g. notifications/initialized)
    try:
        if method == "initialize":
            result = {"protocolVersion": PROTOCOL,
                      "capabilities": {"tools": {}, "prompts": {}},
                      "serverInfo": {"name": "agent-skills", "version": "1.0.0"},
                      "instructions": "Call route_request with the user's words first; it names the skill and "
                                      "commands per step so you do not need to read every SKILL.md."}
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            text, err, data = call_tool(p.get("name"), p.get("arguments") or {})
            result = {"content": [{"type": "text", "text": text}], "isError": err}
            if data is not None:
                result["structuredContent"] = {"plan": data}
        elif method == "prompts/list":
            result = {"prompts": prompts()}
        elif method == "prompts/get":
            result = get_prompt(p.get("name"), p.get("arguments") or {})
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"unknown method {method}"}}
    except KeyError as e:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": f"unknown name {e}"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def selftest():
    """Drive the server through a short session and check each answer. Exit 0 = all good."""
    calls = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": PROTOCOL}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "route_request", "arguments": {
            "request": "로고 시안 뽑아줘 그리고 판매 페이지 카피 다듬어줘"}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "run_check", "arguments": {
            "skill": "logo-design-studio", "script": "logo_check.py", "args": ["examples/after"]}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "run_check", "arguments": {
            "skill": "logo-design-studio", "script": "../../../evil.py"}}},
        {"jsonrpc": "2.0", "id": 6, "method": "prompts/get", "params": {"name": "logo-design-studio",
                                                                         "arguments": {"task": "KIRI 로고"}}},
        {"jsonrpc": "2.0", "id": 7, "method": "nope"},
    ]
    got = {r["id"]: r for r in (handle(c) for c in calls) if r}
    checks = [
        ("initialize", got[1]["result"]["serverInfo"]["name"] == "agent-skills"),
        ("tools/list has 4 tools", len(got[2]["result"]["tools"]) == 4),
        ("route picks logo then marketing",
         [x["skill"] for x in got[3]["result"]["structuredContent"]["plan"]] == ["logo-design-studio", "clear-marketing"]),
        ("run_check runs logo_check", got[4]["result"]["content"][0]["text"].startswith("exit 0")),
        ("run_check refuses other files", got[5]["result"]["isError"]),
        ("prompt wraps the task", "KIRI 로고" in got[6]["result"]["messages"][0]["content"]["text"]),
        ("unknown method errors", got[7]["error"]["code"] == -32601),
        ("notification gets no reply", len(got) == 7),
    ]
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    sys.exit(0 if all(ok for _, ok in checks) else 1)


def main():
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            reply = handle(json.loads(line))
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        if reply:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
