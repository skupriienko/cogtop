# cogtop

[![CI](https://github.com/skupriienko/cogtop/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/cogtop/actions/workflows/ci.yml)
![Version 1.0.1](https://img.shields.io/badge/version-1.0.1-blue.svg)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Stop context-switching burnout: deterministic cognitive load `htop` profiler, 90-minute ultradian scheduler, Zeigarnik 2-minute igniter, and Peak-End archiver with a Pure Safe Rust core.

## The Problem
Context switching and overloaded active-task queues exhaust working memory long before your calendar looks full. Standard to-do lists treat a 45-minute analytical refactor and a 15-minute inbox check as equivalent slots. `cogtop` profiles attention like a systems monitor: it computes cognitive load with switch-residue penalties, maps work into 90-minute ultradian blocks (`lark` / `intermediate` / `owl`) with Miller's-Law `FOCUS-3` caps, collapses choice paralysis into a 2-minute Zeigarnik entry step, and archives sessions using Kahneman Peak-End + SQ3R.

```
JSON Tasks -> [Switch-Penalty Profiler] -> [90m Ultradian Scheduler] -> [2m Zeigarnik Step]
                     |                            |                          |
               Pure Safe Rust             FOCUS-3 active_cap          Peak-End + SQ3R
```

## Installation

```bash
pip install "git+https://github.com/skupriienko/cogtop.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## Quickstart

Deterministic `cogtop` workflows and examples for **Quickstart** are documented below.

### CLI Quickstart

```bash
cogtop doctor
cogtop ignite-zeigarnik tasks.json
cogtop benchmark --iterations 200
```

## Python API Quickstart

```python
from cogtop import ignite_zeigarnik_microstep, profile_cognitive_load

tasks = [
    {
        "id": "t1",
        "title": "Refactor parser",
        "duration_min": 45,
        "complexity": 3,
        "category": "analytical",
    },
    {
        "id": "t2",
        "title": "Triage inbox",
        "duration_min": 15,
        "complexity": 1,
        "category": "routine",
    },
]
load = profile_cognitive_load(tasks)
step = ignite_zeigarnik_microstep(tasks)
```

See [`examples/quickstart.py`](examples/quickstart.py) for a runnable end-to-end script.

## MCP Server Configuration

Add `cogtop-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "cogtop": {
      "command": "cogtop-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

- **`src/cogtop/engine.py` & `models.py`**:
  - `profile_cognitive_load` — Computes `(duration_min / 60.0) * complexity * category_weight * 10.0` plus `switch_penalty` across active category transitions and flags recovery bottlenecks.
  - `schedule_chronos_atp` — Aligns tasks to `lark` / `intermediate` / `owl` chronotypes across 90-minute ultradian blocks while enforcing `active_cap` (default 3).
  - `ignite_zeigarnik_microstep` — Collapses choice overload into a single deterministic 2-minute microstep.
  - `archive_peak_end` & `audit_daily_plan` — Kahneman Peak-End + SQ3R session archiver and daily plan auditor.
- **`src/cogtop/rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust stdio worker (`cogload-chronos-worker`) with exact pure-Python fallback parity.
- **`src/cogtop/cli.py` & `mcp_server.py`**: 9 CLI subcommands (`profile-load`, `schedule-atp`, `ignite-zeigarnik`, `archive-peak-end`, `audit-day`, `doctor`, `ping`, `benchmark`, `mcp`) and 8 MCP tools.
- Full specification: [`docs/spec.md`](docs/spec.md).

## Competitive Comparison Matrix

| Capability | `cogtop` | `ActivityWatch` | `RescueTime` | `Timing` (macOS) | `Timewarrior` (`timew`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Switch-residue cognitive load math | Deterministic (`profile_cognitive_load`) | Passive app logs only | Productivity score | App/doc logs | Manual intervals |
| 90m ultradian chronotype blocks | Built-in (`lark`/`intermediate`/`owl`) | None | None | None | None |
| 2-minute Zeigarnik igniter | Built-in (`ignite_zeigarnik_microstep`) | None | None | None | None |
| Passive background screen tracking | None (stateless JSON input) | Local daemon + watchers | Cloud agent | macOS daemon | Manual CLI start/stop |
| Pure Safe Rust + MCP stdio | Yes (`#![forbid(unsafe_code)]`, `8` tools) | Python/Rust server | Proprietary | Proprietary | C++ CLI |

See [`docs/COMPETITIVE_RESEARCH.md`](docs/COMPETITIVE_RESEARCH.md) and [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for primary sources including Sweller (1988), NASA-TLX (1988), and Gloria Mark (*The Cost of Interrupted Work*).

## When NOT to Use

- Do not use `cogtop` as a team project tracker, calendar sync service, or Gantt chart replacement—it operates statelessly on JSON task lists without a database or calendar integration.
- Do not use it for clinical or medical fatigue diagnosis; its load weights and chronotype curves are deterministic engineering heuristics.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Released under the **MIT** License. See [`LICENSE`](LICENSE) for full terms.
