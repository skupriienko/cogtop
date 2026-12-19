"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'cogload-chronos-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def profile_cognitive_load_raw(
    tasks: Sequence[Mapping[str, Any]],
    *,
    budget_limit: float = 100.0,
    switch_penalty: float = 5.0,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(t) for t in tasks]
    res = _dispatch(
        "profile_cognitive_load",
        {"tasks": norm, "budget_limit": budget_limit, "switch_penalty": switch_penalty},
        backend,
    )
    return (
        res
        if res is not None
        else fallback.profile_cognitive_load(
            norm, budget_limit=budget_limit, switch_penalty=switch_penalty
        )
    )


def schedule_chronos_atp_raw(
    tasks: Sequence[Mapping[str, Any]],
    *,
    chronotype: str = "intermediate",
    active_cap: int = 3,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(t) for t in tasks]
    res = _dispatch(
        "schedule_chronos_atp",
        {"tasks": norm, "chronotype": chronotype, "active_cap": active_cap},
        backend,
    )
    return (
        res
        if res is not None
        else fallback.schedule_chronos_atp(norm, chronotype=chronotype, active_cap=active_cap)
    )


def ignite_zeigarnik_microstep_raw(
    tasks: Sequence[Mapping[str, Any]],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(t) for t in tasks]
    res = _dispatch("ignite_zeigarnik_microstep", {"tasks": norm}, backend)
    return res if res is not None else fallback.ignite_zeigarnik_microstep(norm)


def archive_peak_end_raw(
    events: Sequence[Mapping[str, Any]],
    *,
    markdown_text: str = "",
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(e) for e in events]
    res = _dispatch(
        "archive_peak_end",
        {"events": norm, "markdown_text": markdown_text},
        backend,
    )
    return res if res is not None else fallback.archive_peak_end(norm, markdown_text=markdown_text)


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    tasks = [
        {"id": "t1", "duration_min": 60, "complexity": 3, "category": "analytical", "priority": 3},
        {"id": "t2", "duration_min": 30, "complexity": 2, "category": "creative", "priority": 2},
    ]
    events = [{"label": "win", "valence": 7.0, "order": 1}]

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.profile_cognitive_load(tasks)
        fallback.schedule_chronos_atp(tasks)
        fallback.ignite_zeigarnik_microstep(tasks)
        fallback.archive_peak_end(events, markdown_text="# Plan")
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            profile_cognitive_load_raw(tasks, backend="rust")
            schedule_chronos_atp_raw(tasks, backend="rust")
            ignite_zeigarnik_microstep_raw(tasks, backend="rust")
            archive_peak_end_raw(events, markdown_text="# Plan", backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }
