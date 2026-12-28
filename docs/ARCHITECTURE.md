# cogtop — Architecture

## Overview

`cogtop` is a stateless, zero-dependency cognitive-load profiler, 90-minute ultradian scheduler, Zeigarnik 2-minute igniter, and Peak-End session archiver. It exposes a Python API, CLI (`cogtop`), and stdio JSON-RPC 2.0 MCP server (`cogtop-mcp`, protocol `2026-07-28`), backed by an optional Pure Safe Rust stdio worker (`cogload-chronos-worker`, `#![forbid(unsafe_code)]`) with exact pure-Python fallback parity.

## Pipeline

```
JSON Tasks -> engine.py / models.py -> [Rust worker | Python fallback] -> JSON / CLI / MCP
```

- `src/cogtop/engine.py`: `profile_cognitive_load`, `schedule_chronos_atp`, `ignite_zeigarnik_microstep`, `archive_peak_end`, `audit_daily_plan`.
- `src/cogtop/rust_core/` & `rust/`: Pure Safe Rust stdio worker with deterministic JSON I/O.
- `src/cogtop/cli.py` & `mcp_server.py`: 9 CLI subcommands and 8 MCP tools.

## FMEA (Failure Mode and Effects Analysis)

| ID | Failure Mode | Effect | S | O | D | RPN | Mitigation |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| F1 | Rust worker binary absent | Call cannot invoke native worker | 4 | 4 | 1 | 16 | Automatic pure-Python fallback with exact parity |
| F2 | Invalid task schema / missing keys | Runtime error during load math | 5 | 3 | 2 | 30 | Input validation in `models.py` before scoring |
| F3 | Overloaded `active_cap` input | Unbounded active task list | 3 | 2 | 2 | 12 | Default Miller `FOCUS-3` cap enforced deterministically |
| F4 | Oversized MCP stdio payload | Memory spike / hung reader | 6 | 2 | 2 | 24 | Bounded stdio JSON-RPC framing |

## Verification

- Specification: [`docs/spec.md`](spec.md)
- Tests: `pytest -q` and `cargo test --manifest-path rust/Cargo.toml -q`
## Detailed Architecture: `cogtop`

### Dual-Plane Execution Pipeline
```text
+-------------------------------------------------------------------+
|  Caller Layer: CLI (`cogtop`) | Python API | MCP (`cogtop-mcp`)   |
+-------------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------------+
|  Plane 1: Input Validation & Schema Normalization                 |
|  - Strict typed contracts, empty-input guards, range bounds       |
|  - Zero-egress local execution (no external network telemetry)    |
+-------------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------------+
|  Plane 2: Deterministic Core Engine                               |
|  - Reproducible pure-Python stdlib (and Safe Rust where present)  |
|  - Identical output for identical input across OS/Python versions |
+-------------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------------+
|  Output Layer: Typed Report | JSON | Non-Zero CI Exit Codes       |
+-------------------------------------------------------------------+
```

### Module Boundaries & Parity Invariants
- **Input Plane:** Parses CLI flags, JSON/YAML payloads, or MCP tool calls into validated domain models before computation.
- **Engine Plane:** Performs pure, side-effect-free calculations with explicit boundary guards and deterministic ordering.
- **Transport Plane:** Exposes identical semantics across Python API, CLI subcommands, and Stdio JSON-RPC 2.0 MCP tools.
- **Zero-Egress Guarantee:** No outbound network calls, cloud uploads, or telemetry beacons during validation or analysis.
- **Fallback Parity:** Where an optional Pure Safe Rust accelerator exists, the pure-Python path maintains exact contract parity.

### Operational Flow
1. Receive structured input via CLI, Python SDK, or MCP JSON-RPC `tools/call`.
2. Normalize fields, validate preconditions, and reject malformed payloads early.
3. Execute deterministic analysis or gate evaluation.
4. Emit structured JSON or typed dataclasses with reproducible diagnostics.
5. Return exit code `0` on clean pass or non-zero on gate violation / invalid input.

### Benchmarks & Performance Envelope
| Operation Class | Runtime Target | Memory Profile | Determinism |
| :--- | :--- | :--- | :--- |
| Single-payload validation | `< 5 ms` (local stdlib) | O(n) bounded | 100% deterministic |
| Batch directory/list scan | Linear in input size | Streaming / bounded | Order-invariant |
| MCP stdio round-trip | `< 10 ms` overhead | Stateless per call | Exact JSON-RPC 2.0 |

### AIAG-VDA FMEA (Failure Modes & Effects Analysis)
| # | Failure Mode | Effect | S | O | D | RPN | Mitigation |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | Empty or missing input payload | Crash or misleading pass | 6 | 3 | 2 | 36 | Explicit precondition guard with typed error |
| 2 | Out-of-range numeric parameter | Skewed score / NaN | 7 | 3 | 3 | 63 | Validate bounds before normalization/division |
| 3 | Non-UTF-8 or malformed JSON/text | Unhandled decode exception | 5 | 3 | 2 | 30 | Strict UTF-8 / JSON parse boundary with clean message |
| 4 | Unbounded graph/tree traversal | High latency or recursion limit | 7 | 2 | 2 | 28 | Visited-set tracking and explicit depth caps |
| 5 | Optional Rust binary unavailable | Degraded throughput | 3 | 4 | 2 | 24 | Seamless exact-parity pure-Python fallback |
| 6 | MCP response exceeds character cap | Truncated agent context | 5 | 3 | 2 | 30 | Bounded summary serialization |

### Verification Checklist
- [x] Zero external Python runtime dependencies (where applicable)
- [x] Deterministic output across repeated invocations
- [x] Documented `When NOT to Use` boundaries in `README.md`
- [x] Stdio MCP / CLI / API contract alignment

### Security & Privacy Posture
- All processing happens strictly in-memory or on explicitly requested local paths.
- No credentials, API keys, or external endpoints are required for core execution.
- Safe defaults fail closed on invalid schema inputs rather than silently coercing.
- Suitable for air-gapped CI/CD runners and local developer workstations.
