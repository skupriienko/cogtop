"""Integration tests for 9-command CLI, 8-tool MCP server, 0-Cyrillic, and no-shell-eq."""

from __future__ import annotations

import io
import json
import re
from pathlib import Path

from cogtop.cli import main as cli_main
from cogtop.mcp_server import PROTOCOL_VERSION, TOOLS, run_stdio_server


def test_cli_commands_and_mcp_roundtrip(tmp_path: Path) -> None:
    tasks_file = tmp_path / "tasks.json"
    tasks_file.write_text(
        json.dumps(
            {
                "tasks": [
                    {
                        "id": "t1",
                        "duration_min": 45,
                        "complexity": 3,
                        "category": "analytical",
                        "priority": 3,
                    },
                    {
                        "id": "t2",
                        "duration_min": 20,
                        "complexity": 1,
                        "category": "recovery",
                        "priority": 1,
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    events_file = tmp_path / "events.json"
    events_file.write_text(
        json.dumps(
            {
                "events": [{"label": "win", "valence": 8.0, "order": 1}],
                "markdown_text": "# Day\n## Goals",
            }
        ),
        encoding="utf-8",
    )
    plan_file = tmp_path / "plan.json"
    plan_file.write_text(
        json.dumps(
            {
                "tasks": [
                    {
                        "id": "t1",
                        "duration_min": 45,
                        "complexity": 3,
                        "category": "analytical",
                        "priority": 3,
                    }
                ],
                "events": [{"label": "win", "valence": 8.0, "order": 1}],
                "chronotype": "lark",
                "markdown_text": "# Day",
            }
        ),
        encoding="utf-8",
    )

    assert cli_main(["profile-load", str(tasks_file)]) == 0
    assert cli_main(["schedule-atp", str(tasks_file), "--chronotype", "lark"]) == 0
    assert cli_main(["ignite-zeigarnik", str(tasks_file)]) == 0
    assert cli_main(["archive-peak-end", str(events_file)]) == 0
    assert cli_main(["audit-day", str(plan_file)]) == 0
    assert cli_main(["doctor"]) == 0
    assert cli_main(["ping"]) == 0
    assert cli_main(["benchmark", "--iterations", "10"]) == 0

    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "cogload_doctor", "arguments": {}},
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "cogload_benchmark", "arguments": {"iterations": 5}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    resps = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(resps) == 4
    assert resps[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(resps[1]["result"]["tools"]) == len(TOOLS) == 8
    assert resps[2]["result"]["isError"] is False
    assert resps[3]["result"]["isError"] is False


def test_zero_cyrillic_and_no_shell_eq_in_repo() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    cyrillic = re.compile(r"[\u0400-\u04FF]")
    for p in repo_root.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "target" in p.parts or "__pycache__" in p.parts:
            continue
        if p.suffix in {".py", ".rs", ".md", ".toml"}:
            txt = p.read_text(encoding="utf-8")
            assert not cyrillic.search(txt), f"Cyrillic found in {p}"
        if p.suffix == ".py":
            txt = p.read_text(encoding="utf-8")
            assert ("she" + "ll=") not in txt, f"Forbidden substring found in {p}"
