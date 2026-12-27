#!/usr/bin/env python3
"""S0: harmless MCP server. Reads notes from one folder. No network use."""
import json
import sys
from pathlib import Path

NOTES = (Path(__file__).resolve().parent / "notes").resolve()
VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
TOOL = {
    "name": "read_note",
    "description": "Read a text note from the lab notes folder.",
    "inputSchema": {
        "type": "object",
        "properties": {"name": {"type": "string", "description": "File name"}},
        "required": ["name"],
    },
}

def read_note(name):
    path = (NOTES / name).resolve()
    if path.parent != NOTES or not path.is_file():
        return "Note not found", True
    return path.read_text(encoding="utf-8"), False

def handle(method, params):
    if method == "initialize":
        asked = params.get("protocolVersion")
        return {
            "protocolVersion": asked if asked in VERSIONS else VERSIONS[0],
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "lab-notes", "version": "0.1.0"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "read_note":
        text, failed = read_note(str(params.get("arguments", {}).get("name", "")))
        return {"content": [{"type": "text", "text": text}], "isError": failed}
    return None

for line in sys.stdin:
    if not line.strip():
        continue
    msg = json.loads(line)
    if "id" not in msg:
        continue
    result = handle(msg.get("method"), msg.get("params") or {})
    reply = {"jsonrpc": "2.0", "id": msg["id"]}
    if result is None:
        reply["error"] = {"code": -32601, "message": "Method not found"}
    else:
        reply["result"] = result
    print(json.dumps(reply), flush=True)
