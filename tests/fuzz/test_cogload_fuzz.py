"""Fuzz-style adversarial input tests for cogload-chronos-htop."""
from __future__ import annotations

import io
import json
import random

from cogload_chronos_htop import (
    archive_peak_end,
    ignite_zeigarnik_microstep,
    profile_cognitive_load,
    schedule_chronos_atp,
)
from cogload_chronos_htop.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_random_inputs_parity() -> None:
    rng = random.Random(20260729)
    cats = ["analytical", "creative", "routine", "recovery", "unknown"]
    chronos = ["lark", "intermediate", "owl", "other"]

    for _ in range(40):
        tasks = [
            {
                "id": f"t{i}",
                "duration_min": rng.uniform(0.0, 120.0),
                "complexity": rng.randint(1, 5),
                "category": rng.choice(cats),
                "priority": rng.randint(0, 10),
                "friction": rng.uniform(0.0, 10.0),
                "impact": rng.uniform(0.0, 10.0),
            }
            for i in range(rng.randint(0, 6))
        ]
        assert profile_cognitive_load(tasks, backend="rust") == profile_cognitive_load(
            tasks, backend="python"
        )
        ch = rng.choice(chronos)
        assert schedule_chronos_atp(tasks, chronotype=ch, backend="rust") == schedule_chronos_atp(
            tasks, chronotype=ch, backend="python"
        )
        assert ignite_zeigarnik_microstep(tasks, backend="rust") == ignite_zeigarnik_microstep(
            tasks, backend="python"
        )

    assert archive_peak_end([], markdown_text="", backend="rust") == archive_peak_end(
        [], markdown_text="", backend="python"
    )


def test_fuzz_mcp_oversize_guard() -> None:
    oversized = "x" * (MAX_STDIN_LINE_BYTES + 16) + "\n"
    out = io.StringIO()
    run_stdio_server(io.StringIO(oversized), out)
    resp = json.loads(out.getvalue().strip())
    assert resp["error"]["code"] == -32600
