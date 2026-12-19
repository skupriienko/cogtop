"""Command-line interface for cogtop (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .engine import (
    archive_peak_end,
    audit_daily_plan,
    ignite_zeigarnik_microstep,
    profile_cognitive_load,
    run_doctor,
    schedule_chronos_atp,
)
from .rust_core import benchmark_backends, ping_raw


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any) -> None:
    print(json.dumps(data, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="cogtop",
        description="Cognitive load htop profiler, chronotype ultradian scheduler, Zeigarnik igniter, and Peak-End archiver.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_load = sub.add_parser("profile-load", help="Profile cognitive load and recovery bottleneck")
    p_load.add_argument("input_json", type=Path)
    p_load.add_argument("--budget-limit", type=float, default=100.0)
    p_load.add_argument("--switch-penalty", type=float, default=5.0)
    p_load.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_sched = sub.add_parser(
        "schedule-atp", help="Schedule tasks into ultradian 90m chronotype blocks"
    )
    p_sched.add_argument("input_json", type=Path)
    p_sched.add_argument(
        "--chronotype", choices=("lark", "intermediate", "owl"), default="intermediate"
    )
    p_sched.add_argument("--active-cap", type=int, default=3)
    p_sched.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_ig = sub.add_parser("ignite-zeigarnik", help="Select single 2-minute Zeigarnik microstep")
    p_ig.add_argument("input_json", type=Path)
    p_ig.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_arch = sub.add_parser(
        "archive-peak-end", help="Compute Kahneman Peak-End score and SQ3R skeleton"
    )
    p_arch.add_argument("input_json", type=Path)
    p_arch.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_day = sub.add_parser(
        "audit-day", help="Run full cognitive load, chronotype, microstep, and peak-end audit"
    )
    p_day.add_argument("input_json", type=Path)
    p_day.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    sub.add_parser("doctor", help="Check Rust worker availability and Rust/Python parity")

    p_ping = sub.add_parser("ping", help="Ping the active backend")
    p_ping.add_argument("--backend", choices=("auto", "rust", "python"), default="auto")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)

    if args.command == "profile-load":
        payload = _read_json_input(args.input_json)
        tasks = payload.get("tasks", []) if isinstance(payload, dict) else payload
        _emit(
            profile_cognitive_load(
                tasks,
                budget_limit=args.budget_limit,
                switch_penalty=args.switch_penalty,
                backend=args.backend,
            )
        )
        return 0
    if args.command == "schedule-atp":
        payload = _read_json_input(args.input_json)
        tasks = payload.get("tasks", []) if isinstance(payload, dict) else payload
        _emit(
            schedule_chronos_atp(
                tasks, chronotype=args.chronotype, active_cap=args.active_cap, backend=args.backend
            )
        )
        return 0
    if args.command == "ignite-zeigarnik":
        payload = _read_json_input(args.input_json)
        tasks = payload.get("tasks", []) if isinstance(payload, dict) else payload
        _emit(ignite_zeigarnik_microstep(tasks, backend=args.backend))
        return 0
    if args.command == "archive-peak-end":
        payload = _read_json_input(args.input_json)
        events = payload.get("events", []) if isinstance(payload, dict) else payload
        md = str(payload.get("markdown_text", "")) if isinstance(payload, dict) else ""
        _emit(archive_peak_end(events, markdown_text=md, backend=args.backend))
        return 0
    if args.command == "audit-day":
        payload = _read_json_input(args.input_json)
        _emit(audit_daily_plan(payload, backend=args.backend))
        return 0
    if args.command == "doctor":
        _emit(run_doctor())
        return 0
    if args.command == "ping":
        _emit(ping_raw(backend=args.backend))
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations))
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
