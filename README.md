# cogload-chronos-htop

Zero-dependency cognitive load `htop` budget profiler, chronotype & ultradian 90-minute ATP scheduler (enforcing Miller's-Law FOCUS-3 cap), 2-minute Zeigarnik microstep igniter, and Kahneman Peak-End + SQ3R archiver with a Pure Safe Rust (`#![forbid(unsafe_code)]`) worker core, 9-command CLI, and 8-tool MCP server (`protocolVersion 2026-07-28`).

## Features

1. **`profile_cognitive_load`**: Computes `Duration * Complexity * CategoryWeight + SwitchResiduePenalty` load budget and detects recovery bottlenecks.
2. **`schedule_chronos_atp`**: Aligns analytical, creative, and routine tasks to `lark` / `intermediate` / `owl` chronotypes across anabolic/catabolic ultradian 90m blocks while enforcing the Miller's-Law FOCUS-3 active-task cap.
3. **`ignite_zeigarnik_microstep`**: Collapses choice overload into a single 2-minute Hormesis/Zeigarnik starter.
4. **`archive_peak_end`**: Computes Kahneman Peak-End daily scores and extracts SQ3R heading skeletons from Markdown.

## CLI (9 Subcommands)

```bash
cogload-chronos-htop profile-load tasks.json
cogload-chronos-htop schedule-atp tasks.json --chronotype lark
cogload-chronos-htop ignite-zeigarnik tasks.json
cogload-chronos-htop archive-peak-end events.json
cogload-chronos-htop audit-day plan.json
cogload-chronos-htop doctor
cogload-chronos-htop ping
cogload-chronos-htop benchmark --iterations 200
cogload-chronos-htop mcp
```

## MCP Server (8 Tools)

Protocol version `2026-07-28`, stdio JSON-RPC 2.0 with a 4 MiB per-line stdin guard:
- `cogload_profile`
- `cogload_schedule_atp`
- `cogload_ignite_zeigarnik`
- `cogload_archive_peak_end`
- `cogload_audit_day`
- `cogload_doctor`
- `cogload_ping`
- `cogload_benchmark`

## License

MIT License. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
