# cogload-chronos-htop

[![CI](https://github.com/skupriienko/cogload-chronos-htop/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/cogload-chronos-htop/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Zero-dependency cognitive load htop profiler, chronotype ultradian 90m ATP scheduler, Zeigarnik 2-minute igniter, and Kahneman Peak-End + SQ3R archiver with Pure Safe Rust core.

## Why It Exists

Context switching and overloaded active-task queues silently exhaust working memory. `cogload-chronos-htop` treats human attention like a systems profiler: computing cognitive load budgets with switch-residue penalties, enforcing Miller's-Law `FOCUS-3` caps across 90-minute ultradian blocks, igniting stalled tasks with 2-minute Zeigarnik microsteps, and archiving sessions via Kahneman Peak-End + SQ3R.

## First-Principles Architecture

- **`engine.py` & `models.py`**:
  - `profile_cognitive_load` — Computes `Duration * Complexity * CategoryWeight + SwitchResiduePenalty` and flags recovery bottlenecks.
  - `schedule_chronos_atp` — Aligns tasks to `lark` / `intermediate` / `owl` chronotypes across 90m ultradian blocks while enforcing `FOCUS-3` active caps.
  - `ignite_zeigarnik_microstep` — Breaks inertia with deterministic 2-minute entry microsteps.
  - `archive_peak_end` & `audit_daily_plan` — Kahneman Peak-End + SQ3R session archiver and daily plan auditor.
- **`rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust worker with pure-Python fallback parity.
- **`cli.py` & `mcp_server.py`**: 9 CLI subcommands (`profile-load`, `schedule-atp`, `ignite-zeigarnik`, `archive-peak-end`, `audit-day`, `doctor`, `ping`, `benchmark`, `mcp`) and 8 MCP tools.

## Installation

```bash
pip install "git+https://github.com/skupriienko/cogload-chronos-htop.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

```bash
cogload-chronos-htop doctor
cogload-chronos-htop ignite-zeigarnik --task "Write integration tests"
cogload-chronos-htop benchmark --iterations 200
```

## Python API Quickstart

```python
from cogload_chronos_htop import ignite_zeigarnik_microstep, profile_cognitive_load

step = ignite_zeigarnik_microstep("Write integration tests")
load = profile_cognitive_load([{"name": "Refactor parser", "duration_min": 45, "complexity": 3, "category": "deep"}])
```

## MCP Server Configuration

Add `cogload-chronos-htop-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "cogload-chronos-htop": {
      "command": "cogload-chronos-htop-mcp",
      "args": []
    }
  }
}
```

## License

Released under the **MIT** License. See [`LICENSE`](LICENSE) for full terms.
