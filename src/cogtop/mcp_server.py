"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for cogtop."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .engine import (
    archive_peak_end,
    audit_daily_plan,
    ignite_zeigarnik_microstep,
    profile_cognitive_load,
    run_doctor,
    schedule_chronos_atp,
)
from .rust_core import benchmark_backends, ping_raw

SERVER_NAME = "cogtop-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "cogload_profile",
        "description": "Profile cognitive load budget, switch residue penalty, and recovery bottleneck.",
        "inputSchema": {
            "type": "object",
            "required": ["tasks"],
            "properties": {
                "tasks": {"type": "array"},
                "budget_limit": {"type": "number"},
                "switch_penalty": {"type": "number"},
                "backend": {"type": "string"},
            },
        },
    },
    {
        "name": "cogload_schedule_atp",
        "description": "Schedule tasks into ultradian 90m chronotype blocks enforcing Miller's-Law FOCUS-3 cap.",
        "inputSchema": {
            "type": "object",
            "required": ["tasks"],
            "properties": {
                "tasks": {"type": "array"},
                "chronotype": {"type": "string"},
                "active_cap": {"type": "integer"},
                "backend": {"type": "string"},
            },
        },
    },
    {
        "name": "cogload_ignite_zeigarnik",
        "description": "Collapse choice overload into a single 2-minute Hormesis/Zeigarnik microstep.",
        "inputSchema": {
            "type": "object",
            "required": ["tasks"],
            "properties": {"tasks": {"type": "array"}, "backend": {"type": "string"}},
        },
    },
    {
        "name": "cogload_archive_peak_end",
        "description": "Compute Kahneman Peak-End daily score and SQ3R heading skeleton.",
        "inputSchema": {
            "type": "object",
            "required": ["events"],
            "properties": {
                "events": {"type": "array"},
                "markdown_text": {"type": "string"},
                "backend": {"type": "string"},
            },
        },
    },
    {
        "name": "cogload_audit_day",
        "description": "Run full cognitive load, chronotype scheduling, microstep, and peak-end audit.",
        "inputSchema": {
            "type": "object",
            "required": ["plan"],
            "properties": {"plan": {"type": "object"}, "backend": {"type": "string"}},
        },
    },
    {
        "name": "cogload_doctor",
        "description": "Verify Pure Safe Rust worker availability and Rust/Python parity.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "cogload_ping",
        "description": "Ping the active Rust or Python backend.",
        "inputSchema": {"type": "object", "properties": {"backend": {"type": "string"}}},
    },
    {
        "name": "cogload_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    backend = str(args.get("backend", "auto"))
    if name == "cogload_profile":
        return profile_cognitive_load(
            args["tasks"],
            budget_limit=float(args.get("budget_limit", 100.0)),
            switch_penalty=float(args.get("switch_penalty", 5.0)),
            backend=backend,
        )
    if name == "cogload_schedule_atp":
        return schedule_chronos_atp(
            args["tasks"],
            chronotype=str(args.get("chronotype", "intermediate")),
            active_cap=int(args.get("active_cap", 3)),
            backend=backend,
        )
    if name == "cogload_ignite_zeigarnik":
        return ignite_zeigarnik_microstep(args["tasks"], backend=backend)
    if name == "cogload_archive_peak_end":
        return archive_peak_end(
            args["events"],
            markdown_text=str(args.get("markdown_text", "")),
            backend=backend,
        )
    if name == "cogload_audit_day":
        return audit_daily_plan(args["plan"], backend=backend)
    if name == "cogload_doctor":
        return run_doctor()
    if name == "cogload_ping":
        return ping_raw(backend=backend)
    if name == "cogload_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
