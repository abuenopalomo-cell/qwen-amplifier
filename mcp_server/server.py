"""Minimal MCP stdio server using only Python's standard library."""
import json
import os
import sys
import urllib.error
import urllib.request

BASE = os.getenv("QWEN_AMPLIFIER_URL", "http://127.0.0.1:8000").rstrip("/")
PROTOCOL = "2024-11-05"

def gateway(path, payload=None, timeout=60):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, headers={"Content-Type": "application/json"}, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.loads(response.read().decode())
    except (urllib.error.URLError, urllib.error.HTTPError) as exc:
        raise RuntimeError(f"Gateway request failed: {exc}") from exc

TOOLS = [
    {"name":"qwen_submit_task","description":"Send a programming task to Qwen3 4B running on GitHub Actions.","inputSchema":{"type":"object","properties":{"task":{"type":"string","description":"Task for Qwen"}},"required":["task"]}},
    {"name":"qwen_task_status","description":"Get the status of a GitHub Actions task.","inputSchema":{"type":"object","properties":{"run_id":{"type":"integer"}},"required":["run_id"]}},
    {"name":"qwen_task_result","description":"Get the result artifact of a completed Qwen task.","inputSchema":{"type":"object","properties":{"run_id":{"type":"integer"}},"required":["run_id"]}},
]

def call_tool(name, args):
    if name == "qwen_submit_task":
        return gateway("/api/tasks", {"task": args.get("task", "")}, 45)
    if name == "qwen_task_status":
        return gateway(f"/api/tasks/{int(args['run_id'])}")
    if name == "qwen_task_result":
        return gateway(f"/api/tasks/{int(args['run_id'])}/result", timeout=90)
    raise ValueError("Unknown tool: " + name)

def send(message):
    sys.stdout.write(json.dumps(message, ensure_ascii=False) + "\\n")
    sys.stdout.flush()

def handle(msg):
    method = msg.get("method")
    ident = msg.get("id")
    if method == "notifications/initialized":
        return
    if method == "initialize":
        result = {"protocolVersion": PROTOCOL, "capabilities":{"tools":{"listChanged":False}}, "serverInfo":{"name":"qwen-amplifier","version":"0.1.1"}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = msg.get("params", {})
        try:
            value = call_tool(params.get("name"), params.get("arguments", {}))
            result = {"content":[{"type":"text","text":json.dumps(value,ensure_ascii=False)}],"isError":False}
        except Exception as exc:
            result = {"content":[{"type":"text","text":str(exc)}],"isError":True}
    else:
        if ident is not None:
            send({"jsonrpc":"2.0","id":ident,"error":{"code":-32601,"message":"Method not found"}})
        return
    if ident is not None:
        send({"jsonrpc":"2.0","id":ident,"result":result})

def main():
    for line in sys.stdin:
        try:
            msg = json.loads(line)
            if isinstance(msg, dict):
                handle(msg)
        except Exception as exc:
            send({"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":str(exc)}})

if __name__ == "__main__":
    main()
