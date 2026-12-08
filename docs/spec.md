# cogtop Technical Specification

## Overview
`cogtop` (v1.0.1) is a zero-dependency cognitive load profiler, chronotype ultradian 90-minute ATP scheduler, Zeigarnik 2-minute microstep igniter, and Kahneman Peak-End + SQ3R session archiver. It runs with a Pure Safe Rust (`#![forbid(unsafe_code)]`) stdio worker (`cogload-chronos-worker`) and an exact-parity pure-Python fallback.

## Architecture
- `src/cogtop/engine.py` & `models.py`: High-level typed API (`profile_cognitive_load`, `schedule_chronos_atp`, `ignite_zeigarnik_microstep`, `archive_peak_end`, `audit_daily_plan`, `run_doctor`).
- `src/cogtop/rust_core/`: Subprocess stdio JSON worker bridge (`worker.py`) with automatic fallback (`fallback.py`).
- `rust/src/`: Pure Safe Rust crate `cogload_chronos_core` (`lib.rs`, `main.rs`).
- `src/cogtop/cli.py`: 9 subcommands (`profile-load`, `schedule-atp`, `ignite-zeigarnik`, `archive-peak-end`, `audit-day`, `doctor`, `ping`, `benchmark`, `mcp`).
- `src/cogtop/mcp_server.py`: Stdio JSON-RPC 2.0 MCP server (`protocolVersion: 2026-07-28`).

## Core Mechanics
1. **Cognitive Load Profiling**: Computes `(duration_min / 60.0) * complexity * category_weight * 10.0` per task (`analytical`: 1.5, `creative`: 1.4, `routine`: 0.8, `recovery`: 0.0), adds `switch_penalty` for active category transitions, and flags recovery bottlenecks.
2. **Ultradian ATP Scheduling**: Maps tasks into 90-minute blocks aligned to `lark`, `intermediate`, or `owl` chronotypes while enforcing Miller's-Law `active_cap` (default 3).
3. **Zeigarnik Igniter**: Collapses choice overload into a single deterministic 2-minute entry microstep.
4. **Peak-End + SQ3R Archiver**: Scores session quality from peak and end events and emits an SQ3R summary skeleton.
