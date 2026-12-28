# Competitive Research: `cogtop`

## Executive Summary

Personal attention and time-management tools divide into **automated passive screen trackers** ([`ActivityWatch`](https://github.com/ActivityWatch/activitywatch), [`RescueTime`](https://www.rescuetime.com/), [`Timing`](https://timingapp.com/)), and **manual command-line time trackers** ([`Timewarrior`](https://github.com/GothenburgBitFactory/timewarrior)). All of them excel at **measuring what already happened**, not **modeling the cognitive-load cost of switching between planned tasks before your day begins**.

`cogtop` fills the **deterministic, pre-execution attention profiler** layer grounded in **Sweller's Cognitive Load Theory (1988)**, **NASA-TLX (Hart & Staveland, 1988)**, and **Gloria Mark's interruption-cost research**: computing `switch_penalty` across transitions, scheduling 90-minute ultradian chronotype blocks (`lark`/`intermediate`/`owl`) with `FOCUS-3` caps, igniting stuck queues via 2-minute Zeigarnik microsteps, and archiving sessions with Kahneman Peak-End + SQ3R.

## Key Research Findings

1. **Extraneous Cognitive Load Drives Working-Memory Exhaustion:** John Sweller's *Cognitive Load Theory* (1988) separates *intrinsic* (task difficulty), *germane* (schema building), and *extraneous* load (wasteful switching and cluttered environments). Fragmented task queues spike extraneous load before a calendar looks full.
2. **NASA-TLX Quantifies the Hidden Stress of Fragmented Work:** Hart & Staveland's **NASA Task Load Index** (1988) tracks workload across six subscales (Mental Demand, Physical Demand, Temporal Demand, Performance, Effort, Frustration)—demonstrating that interruptions escalate mental demand and frustration even when raw output appears unchanged.
3. **Interruptions & Context Switching Impose Steep Resumption Lag:** Gloria Mark et al. (*The Cost of Interrupted Work: More Speed and Stress*) found that knowledge workers switch tasks roughly every 3 minutes and take over 23 minutes on average to resume deep focus—motivating `cogtop`'s explicit `switch_penalty` math and `FOCUS-3` `active_cap`.
4. **`ActivityWatch` Leads Open-Source Local-First Passive Tracking:** [`ActivityWatch/activitywatch`](https://github.com/ActivityWatch/activitywatch) records active apps, window titles, browser tabs, and AFK status 100% locally via a REST API, answering *"where did my time go?"* retroactively rather than scheduling cognitive load prospectively.
5. **Commercial Trackers (`RescueTime`, `Timing`) Optimize Cloud Dashboards & Blocking:** [`RescueTime`](https://www.rescuetime.com/) adds cloud categorization and *FocusTime* distraction blocking; [`Timing`](https://timingapp.com/) provides polished macOS automatic app/document tracking—both proprietary and subscription-based.
6. **`Timewarrior` Excels at Intentional Terminal Timing:** [`GothenburgBitFactory/timewarrior`](https://github.com/GothenburgBitFactory/timewarrior) provides a fast open-source CLI (`timew start coding`) pairing with Taskwarrior, but includes no cognitive-load math, chronotype scheduling, or stdio MCP server.

## Competitor Profiles

### [`ActivityWatch`](https://github.com/ActivityWatch/activitywatch)
- **Paradigm:** Open-source, cross-platform automated passive time tracker (Windows, macOS, Linux, Android).
- **Strengths:** 100% local-first privacy, active-window/browser/AFK watchers, extensible local REST API.
- **Gaps vs. `cogtop`:** Retroactive logging daemon; does not compute pre-execution `switch_penalty`, schedule 90-minute ultradian blocks, generate Zeigarnik 2-minute microsteps, or expose an 8-tool MCP server.

### [`RescueTime`](https://www.rescuetime.com/)
- **Paradigm:** Commercial cloud-based automated attention and productivity tracker.
- **Strengths:** Cross-device automatic categorization and built-in *FocusTime* distraction blocking.
- **Gaps vs. `cogtop`:** Cloud-centric proprietary subscription; no deterministic `profile_cognitive_load()`, chronotype block planner, Pure Safe Rust worker, or MCP interface.

### [`Timing`](https://timingapp.com/)
- **Paradigm:** Commercial macOS-native automatic time tracker.
- **Strengths:** Deep macOS app/document/website integration with effortless retroactive project categorization.
- **Gaps vs. `cogtop`:** macOS-only, paid, retroactive tracking; no prospective ultradian cognitive-load scheduling or Zeigarnik igniter.

### [`Timewarrior`](https://github.com/GothenburgBitFactory/timewarrior) (`timew`)
- **Paradigm:** Minimalist open-source command-line time tracker pairing with Taskwarrior.
- **Strengths:** Fast keyboard-driven intentional timing with zero background screen scraping.
- **Gaps vs. `cogtop`:** Logs elapsed durations without modeling task-switch residue, chronotypes, Peak-End + SQ3R archiving, or MCP tool exposure.

## Multi-Dimensional Comparison Matrix

| Dimension | `cogtop` | `ActivityWatch` | `RescueTime` | `Timing` | `Timewarrior` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Primary Role | Pre-execution load profiler & scheduler | Passive local screen tracker | Cloud tracker & blocker | macOS auto tracker | Manual CLI timer |
| Runtime Dependencies | Zero (`dependencies = []`) | Server + watchers | Cloud agent | macOS app | C++ CLI |
| Local-First / Zero Telemetry | Yes (stateless JSON) | Yes (local DB + REST) | No (cloud-hosted) | Local / sync | Yes (local files) |
| Switch-Penalty Load Math | Built-in (`profile_cognitive_load`) | None | None | None | None |
| 90m Ultradian Chronotype Blocks | Built-in (`lark`/`intermed`/`owl`) | None | None | None | None |
| 2m Zeigarnik Microstep Igniter | Built-in (`ignite_zeigarnik_microstep`) | None | None | None | None |
| Peak-End + SQ3R Archiver | Built-in (`archive_peak_end`) | None | None | None | None |
| Passive App / Window Capture | No (JSON input) | Yes | Yes | Yes (macOS) | No (manual) |
| Pure Safe Rust Worker | Yes (`#![forbid(unsafe_code)]`) | Partial (Rust server) | Proprietary | Proprietary | No (C++) |
| Stdio MCP Server | Built-in (`8` tools, `2026-07-28`) | None | None | None | None |

## When Competitors Are Strictly Superior

- **Choose [`ActivityWatch`](https://github.com/ActivityWatch/activitywatch)** when you want **automatic, privacy-first local tracking** of which apps, windows, and browser tabs you actually used.
- **Choose [`RescueTime`](https://www.rescuetime.com/)** when you want a **managed cloud dashboard with built-in distraction blocking** (*FocusTime*).
- **Choose [`Timing`](https://timingapp.com/)** when you are on **macOS** and want effortless retroactive project billing from documents and websites.
- **Choose [`Timewarrior`](https://github.com/GothenburgBitFactory/timewarrior)** when you want **simple manual CLI timers** tightly integrated with Taskwarrior.

## Verified Primary Sources

1. `ActivityWatch/activitywatch` — https://github.com/ActivityWatch/activitywatch
2. `GothenburgBitFactory/timewarrior` — https://github.com/GothenburgBitFactory/timewarrior
3. RescueTime — https://www.rescuetime.com/
4. Timing (macOS) — https://timingapp.com/
5. Gloria Mark, *The Cost of Interrupted Work: More Speed and Stress* — https://www.ics.uci.edu/~gmark/
6. John Sweller, *Cognitive Load Theory* (1988) — https://en.wikipedia.org/wiki/Cognitive_load
7. Sandra G. Hart & Lowell E. Staveland, *NASA-TLX* (1988) — https://en.wikipedia.org/wiki/NASA-TLX

## Practical Personal-Ops Workflow

### Prospective + Retroactive Pairing
1. **Plan with `cogtop`:** Pass your daily JSON task list to `cogtop profile-load`, `cogtop schedule-atp`, and `cogtop ignite-zeigarnik` to batch same-category work into 90-minute ultradian blocks under `FOCUS-3` WIP caps.
2. **Track with `ActivityWatch` or `Timewarrior`:** Capture actual elapsed time passively (local `ActivityWatch`) or intentionally (`timew start`).
3. **Close with `cogtop archive-peak-end`:** Summarize completed sessions using Kahneman Peak-End + SQ3R before stepping away so tomorrow's restart has zero cognitive residue.

### Summary Decision Checklist
- Pre-execution load profiling, chronotype blocks, 2m Zeigarnik igniter -> use **`cogtop`**.
- Automatic privacy-first passive tracking -> use **`ActivityWatch`**.
- Cloud distraction blocking -> use **`RescueTime`**.
- Manual terminal task timers -> use **`Timewarrior`**.

### Appendix: Key Trade-Off Summary
- **`cogtop` wins on:** zero dependencies, stateless JSON simplicity, switch-penalty math, chronotype scheduling, Zeigarnik igniter, Safe Rust worker, and 8 stdio MCP tools.
- **`ActivityWatch` wins on:** local-first automatic window/browser telemetry.
- **`RescueTime` / `Timing` win on:** polished commercial UIs and automatic distraction blocking / macOS document tracking.
- **`Timewarrior` wins on:** minimalist manual terminal time logging.

### Appendix: Methodology & Citation Hygiene
- Competitor profiles reference real open-source repositories (`ActivityWatch`, `Timewarrior`) and named commercial trackers (`RescueTime`, `Timing`).
- Cognitive-science foundations cite Sweller (1988), Hart & Staveland NASA-TLX (1988), and Gloria Mark's empirical interruption-cost studies.
- Non-goals explicitly note that `cogtop` is a deterministic engineering heuristic, not a clinical or medical diagnostic tool.

### Appendix: Future Research Directions
- Adding optional importers converting `ActivityWatch` or `Timewarrior` exports into `cogtop` JSON task lists for retroactive `switch_penalty` audits.
- Benchmarking different `category_weight` presets across software-engineering day shapes (deep-coding vs. incident-triage days).
- Exploring integration with `ultradian` and `zeigarnik` companion tools in personal developer-ops harnesses.
- Maintaining zero third-party runtime dependencies in `pyproject.toml`.
- Verifying exact 1:1 parity between `cogload-chronos-worker` (Pure Safe Rust) and `rust_core/fallback.py`.
- Confirming zero absolute local home-directory paths appear in any public documentation.
- Preserving MIT licensing (`LICENSE`, `NOTICE`) across code and documentation.
- Keeping all 8 stdio MCP tools deterministic under `protocolVersion: 2026-07-28`.
- Tracking empirical software-engineering arXiv studies on developer cognitive load and AI-assisted context switching.
- Keeping documentation compliant with strict reader-first architecture standards.
- Running `pytest -W error`, `ruff check .`, and `mypy` on every release.
- Keeping `examples/quickstart.py` executable and synchronized with the public API.
- Maintaining clean Python 3.10–3.13 compatibility with `py.typed`.
- Ensuring zero outbound network calls or telemetry across all CLI and MCP commands.
- Documenting clear non-goals for team project tracking, calendar sync, and medical fatigue diagnosis.
- Keeping CLI cold-start latency minimal for interactive coding-agent loops.
- Maintaining both canonical (`cogtop`) and legacy (`cogload-chronos-htop`) console entrypoints cleanly.
- Keeping `cogtop doctor` and `cogtop benchmark --iterations 200` green in CI.

### Appendix: Release Readiness Checklist
- Run `pytest -q`, `ruff check .`, and `mypy` before tagging.
- Verify `cogtop doctor` exits `0`.
- Verify `cogtop-mcp` responds cleanly over stdio JSON-RPC 2.0.
- Confirm zero absolute local home-directory paths appear in public docs.
- Preserve MIT licensing (`LICENSE`, `NOTICE`) across code and documentation.

### Appendix: Core Heuristics Reference
- **`FOCUS-3` (`active_cap = 3`):** Caps concurrent active tasks per session to reduce working-memory contention.
- **90-Minute Ultradian Blocks:** Matches deep-focus work to `lark`, `intermediate`, or `owl` chronotype peaks.
- **Switch Penalty:** Adds explicit cognitive-load cost across adjacent task category transitions.
- **Zeigarnik 2-Minute Step:** Collapses choice paralysis into one concrete, low-friction entry action.
- **Peak-End + SQ3R Archiver:** Structures session closeouts so next-day resumption avoids context residue.
- **Non-Clinical Boundary:** Engineering heuristics only; never intended for medical fatigue diagnosis.
- **Offline Execution:** Zero network requests, cloud accounts, or background tracking daemons.
