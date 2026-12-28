# `cogtop` Architecture

## Overview

`cogtop` is a zero-dependency, stateless cognitive-load profiler, 90-minute ultradian chronotype scheduler, 2-minute Zeigarnik task igniter, and Kahneman Peak-End + SQ3R session archiver (`dependencies = []`, Python 3.10+). Designed like a systems `htop` monitor for human attention, it prevents context-switching burnout by quantifying switch-residue penalties across active task transitions and capping active work with Miller's-Law `FOCUS-3` limits.

The package ships both canonical (`cogtop`, `cogtop-mcp`) and legacy (`cogload-chronos-htop`, `cogload-chronos-htop-mcp`) console entrypoints, a 9-subcommand CLI, an 8-tool stdio JSON-RPC 2.0 MCP server (`protocolVersion: 2026-07-28`), and an optional Pure Safe Rust (`#![forbid(unsafe_code)]`) worker (`cogload-chronos-worker`) with exact pure-Python fallback parity.

## Dual-Plane System Architecture

```text
  JSON Task List (id, title, duration_min, complexity, category)
                               |
                               v
  +----------------------------------------------------------------+
  |  Public Surface: CLI (cogtop) | Python SDK | MCP (8 tools)     |
  |  profile-load | schedule-atp | ignite-zeigarnik |              |
  |  archive-peak-end | audit-day | doctor | ping | benchmark | mcp|
  +------------------------------+---------------------------------+
                                 |
                                 v
  +----------------------------------------------------------------+
  |       Core Engine (src/cogtop/engine.py + models.py)           |
  |  profile_cognitive_load()   -> load + switch_penalty           |
  |  schedule_chronos_atp()     -> 90m blocks (lark/intermed/owl)  |
  |  ignite_zeigarnik_microstep()-> single 2m entry step           |
  |  archive_peak_end()         -> Kahneman Peak-End + SQ3R        |
  |  audit_daily_plan()         -> full daily-plan audit           |
  +------------------------------+---------------------------------+
                                 |
               +-----------------+-----------------+
               v                                   v
  [cogload-chronos-worker (Rust)]       [rust_core/ Fallback]
  (#![forbid(unsafe_code)])             (exact 1:1 Python parity)
               +-----------------+-----------------+
                                 v
    Deterministic JSON Load Profile | Schedule | 2m Step | Archive
```

## Module & Symbol Responsibilities

| Path / Component | Key Symbols / Commands | Responsibility |
| :--- | :--- | :--- |
| `src/cogtop/engine.py` | `profile_cognitive_load()`, `schedule_chronos_atp()`, `ignite_zeigarnik_microstep()`, `archive_peak_end()`, `audit_daily_plan()` | Deterministic cognitive-load math, chronotype scheduling, Zeigarnik microstep selection, Peak-End archiving, and daily-plan auditing. |
| `src/cogtop/models.py` | Typed task/report dataclasses | Structured, immutable data contracts shared across CLI, Python SDK, and MCP tools. |
| `src/cogtop/rust_core/` & `rust/` | `cogload-chronos-worker` | `#![forbid(unsafe_code)]` Pure Safe Rust stdio worker accelerating load profiling and scheduling with exact pure-Python parity. |
| `src/cogtop/cli.py` | `cogtop` / `cogload-chronos-htop` (`9` subcommands) | Deterministic CLI (`profile-load`, `schedule-atp`, `ignite-zeigarnik`, `archive-peak-end`, `audit-day`, `doctor`, `ping`, `benchmark`, `mcp`). |
| `src/cogtop/mcp_server.py` | `cogtop-mcp` / `cogload-chronos-htop-mcp` (`8` tools) | Stdio JSON-RPC 2.0 MCP server (`protocolVersion: 2026-07-28`) with zero external network calls. |

## Core Load & Scheduling Formulas

1. **Cognitive Load (`profile_cognitive_load`):**
   ```text
   base_load = (duration_min / 60.0) * complexity * category_weight * 10.0
   total_load = sum(base_load) + sum(switch_penalty across category transitions)
   ```
   Flags recovery bottlenecks whenever active queues spike extraneous switching load.
2. **Ultradian Chronotype Scheduling (`schedule_chronos_atp`):** Maps high-complexity tasks into peak 90-minute ultradian blocks for `lark`, `intermediate`, or `owl` chronotypes while enforcing `active_cap` (default `3`, `FOCUS-3`).
3. **Zeigarnik Igniter (`ignite_zeigarnik_microstep`):** Collapses choice paralysis across competing tasks into a single deterministic 2-minute entry action.
4. **Peak-End + SQ3R Archiver (`archive_peak_end`):** Structures end-of-session summaries for clean resumption without leaving nagging open loops.

## AIAG-VDA FMEA Table

| Failure Mode | Potential Effect | Severity | Cause | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| Excessive category switching in plan | Working-memory burnout | 8 | Interleaving `analytical` & `routine` tasks | 4 | `profile_cognitive_load()` | Quantify `switch_penalty` and batch same-category work |
| Overloaded active queue (`> 3` items) | Choice paralysis & context residue | 7 | No WIP limit on daily plan | 4 | `schedule_chronos_atp()` | Enforce default `active_cap = 3` (`FOCUS-3`) |
| Treated as medical/clinical tool | Unsafe health interpretation | 9 | Misuse of heuristic load weights | 2 | Docs review | Explicitly state non-clinical heuristic boundary in `When NOT to Use` |
| Rust worker binary unavailable | CLI failure on Python-only install | 4 | Installed without Cargo build | 4 | Fallback router | Automatic 1:1 pure-Python fallback |
| Ambiguous start step causes stalling | Zero progress on deep task | 6 | Oversized initial action | 3 | `ignite_zeigarnik_microstep()` | Emit a concrete 2-minute entry microstep |

## Operational Boundaries & Non-Goals

- **Not a Passive Background Tracker or Team PM Tool:** Operates statelessly on caller-supplied JSON task lists; use **`ActivityWatch`** for automatic local screen tracking or **`Timewarrior`** for manual terminal session timers.
- **Not a Medical/Clinical Fatigue Diagnostic:** Load weights and chronotype curves are deterministic engineering heuristics, not clinical assessments.

## Verification Strategy

- `pytest -q` (with `-W error` and Hypothesis property tests) validates load math, scheduling caps, and Rust/Python parity.
- `ruff check .` (`line-length = 100`) and `mypy` enforce code hygiene and type safety (`py.typed`).
- `cogtop doctor` and `cogtop benchmark --iterations 200` verify end-to-end runtime health.

## Compatibility & Runtime Matrix

| Environment | Support | Notes |
| :--- | :--- | :--- |
| Python 3.10–3.13 | Primary | Zero third-party runtime dependencies (`dependencies = []`) |
| Rust Worker (`cogload-chronos-worker`) | Optional | `#![forbid(unsafe_code)]` stdio worker |
| CLI (`cogtop`) | Supported | 9 deterministic subcommands + legacy alias |
| MCP (`cogtop-mcp`) | Supported | 8 stdio JSON-RPC 2.0 tools (`2026-07-28`) |

## Additional Implementation Notes

- **Zero External Telemetry:** Task lists never leave the local host or CI runner.
- **MIT License:** Permissive open-source licensing (`LICENSE`, `NOTICE`).
- **Dual Entrypoints:** Both `cogtop` and legacy `cogload-chronos-htop` aliases resolve cleanly.
- **Stateless Design:** No background daemon, SQLite database, or calendar sync required.
- **Deterministic Outputs:** Identical JSON task lists yield identical load scores, schedules, and microsteps.
- **Cross-Platform:** Runs identically on Linux, macOS, and Windows workstations.
- **Fast Cold Start:** Single-command execution finishes in milliseconds.
- **Typed API:** Ships `py.typed` for clean downstream integration.
- **Interactive Lab:** Paired with browser demo at `https://skupriienko.github.io/#ai-lab`.
- **Minimal Attack Surface:** Pure Python stdlib plus `#![forbid(unsafe_code)]` Rust eliminates transitive dependency CVEs.
- **Warning-Free Tests:** `pytest` runs with `-W error`.
- **Zero Calendar Side Effects:** Never mutates external calendars or project-management boards.
- **Clear Non-Goals:** Keeps team PM, cloud sync, and clinical fatigue diagnostics strictly out of scope.
- **Composable with Trackers:** Pairs cleanly with `ActivityWatch` or `Timewarrior` exports converted to JSON task lists.
- **Deterministic Benchmarking:** `cogtop benchmark --iterations 200` confirms repeatable execution latency.
- **Clean Error Handling:** Validates malformed task JSON cleanly with actionable error messages.
- **Lightweight Container Fit:** Runs effortlessly inside minimal Python 3.10+ CI containers.
