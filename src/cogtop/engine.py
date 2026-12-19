"""High-level cognitive load, chronotype scheduling, Zeigarnik, and Peak-End API."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from .rust_core import (
    archive_peak_end_raw,
    ignite_zeigarnik_microstep_raw,
    ping_raw,
    profile_cognitive_load_raw,
    schedule_chronos_atp_raw,
    using_rust_backend,
)


def profile_cognitive_load(
    tasks: Sequence[Mapping[str, Any]],
    *,
    budget_limit: float = 100.0,
    switch_penalty: float = 5.0,
    backend: str = "auto",
) -> dict[str, Any]:
    """Profile cognitive load budget, switch residue penalty, and recovery bottleneck."""
    return profile_cognitive_load_raw(
        tasks, budget_limit=budget_limit, switch_penalty=switch_penalty, backend=backend
    )


def schedule_chronos_atp(
    tasks: Sequence[Mapping[str, Any]],
    *,
    chronotype: str = "intermediate",
    active_cap: int = 3,
    backend: str = "auto",
) -> dict[str, Any]:
    """Schedule tasks into ultradian 90m chronotype blocks enforcing Miller's-Law FOCUS-3 cap."""
    return schedule_chronos_atp_raw(
        tasks, chronotype=chronotype, active_cap=active_cap, backend=backend
    )


def ignite_zeigarnik_microstep(
    tasks: Sequence[Mapping[str, Any]],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Collapse choice overload into a single 2-minute Hormesis/Zeigarnik microstep."""
    return ignite_zeigarnik_microstep_raw(tasks, backend=backend)


def archive_peak_end(
    events: Sequence[Mapping[str, Any]],
    *,
    markdown_text: str = "",
    backend: str = "auto",
) -> dict[str, Any]:
    """Compute Kahneman Peak-End daily score and SQ3R heading skeleton."""
    return archive_peak_end_raw(events, markdown_text=markdown_text, backend=backend)


def audit_daily_plan(
    plan: Mapping[str, Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Run load profiling, chronotype scheduling, microstep ignition, and peak-end archival."""
    tasks = plan.get("tasks") or []
    events = plan.get("events") or []
    chronotype = str(plan.get("chronotype", "intermediate"))
    budget_limit = float(plan.get("budget_limit", 100.0))
    active_cap = int(plan.get("active_cap", 3))
    markdown_text = str(plan.get("markdown_text", ""))

    load_res = profile_cognitive_load(tasks, budget_limit=budget_limit, backend=backend)
    sched_res = schedule_chronos_atp(
        tasks, chronotype=chronotype, active_cap=active_cap, backend=backend
    )
    ignite_res = ignite_zeigarnik_microstep(tasks, backend=backend)
    archive_res = archive_peak_end(events, markdown_text=markdown_text, backend=backend)

    return {
        "ok": bool(load_res["ok"] and sched_res["ok"]),
        "load": load_res,
        "schedule": sched_res,
        "ignition": ignite_res,
        "archive": archive_res,
    }


def run_doctor() -> dict[str, Any]:
    """Verify Rust worker availability and Rust/Python parity."""
    rust_avail = using_rust_backend()
    tasks = [{"id": "t1", "duration_min": 45, "complexity": 3, "category": "analytical"}]
    py_res = profile_cognitive_load(tasks, backend="python")
    parity_ok = True
    ping_info = ping_raw(backend="auto")
    if rust_avail:
        rs_res = profile_cognitive_load(tasks, backend="rust")
        parity_ok = py_res == rs_res
    return {
        "ok": parity_ok,
        "rust_available": rust_avail,
        "forbid_unsafe": bool(ping_info.get("forbid_unsafe", True)),
        "parity_ok": parity_ok,
        "version": str(ping_info.get("version", "1.0.0")),
    }
