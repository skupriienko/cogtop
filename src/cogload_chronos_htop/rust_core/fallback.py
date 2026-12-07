"""Pure-Python fallback implementation with exact Rust parity for cogload-chronos-htop."""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

VERSION = "1.0.0"


def ping() -> dict[str, Any]:
    return {
        "pong": True,
        "forbid_unsafe": True,
        "version": VERSION,
    }


def _round_scale(x: float, scale: float) -> float:
    if not math.isfinite(x) or x == 0.0:
        return 0.0
    sign = -1.0 if x < 0.0 else 1.0
    val = math.floor(abs(x) * scale + 0.5) / scale
    out = sign * val
    return 0.0 if out == 0.0 else out


def _as_float(val: Any, default: float) -> float:
    if isinstance(val, bool) or val is None:
        return default
    if isinstance(val, (int, float)) and math.isfinite(float(val)):
        return float(val)
    return default


def _as_int(val: Any, default: int) -> int:
    if isinstance(val, bool) or val is None:
        return default
    if isinstance(val, int):
        return val
    if isinstance(val, float) and math.isfinite(val) and val.is_integer():
        return int(val)
    return default


def _category_weight(cat: str) -> float:
    if cat == "analytical":
        return 1.5
    if cat == "creative":
        return 1.4
    if cat == "recovery":
        return 0.0
    return 0.8


def profile_cognitive_load(
    tasks: Sequence[Mapping[str, Any]],
    budget_limit: float = 100.0,
    switch_penalty: float = 5.0,
) -> dict[str, Any]:
    budget = max(0.0, _as_float(budget_limit, 100.0))
    penalty = max(0.0, _as_float(switch_penalty, 5.0))

    raw_load = 0.0
    switch_count = 0
    total_min = 0.0
    recovery_min = 0.0
    prev_active_cat: str | None = None
    breakdown: list[dict[str, Any]] = []
    task_count = 0

    for item in tasks:
        task_count += 1
        tid = str(item.get("id", "")).strip()
        dur = max(0.0, _as_float(item.get("duration_min"), 30.0))
        comp = max(0.0, _as_float(item.get("complexity"), 2.0))
        cat_raw = str(item.get("category", "routine") or "routine").strip().lower()
        cat = cat_raw if cat_raw in {"analytical", "creative", "routine", "recovery"} else "routine"

        total_min += dur
        if cat == "recovery":
            recovery_min += dur
        else:
            if prev_active_cat is not None and prev_active_cat != cat:
                switch_count += 1
            prev_active_cat = cat

        load = (dur / 60.0) * comp * _category_weight(cat) * 10.0
        raw_load += load
        breakdown.append(
            {
                "id": tid,
                "category": cat,
                "load": _round_scale(load, 10000.0),
            }
        )

    switch_penalty_total = float(switch_count) * penalty
    total_load = raw_load + switch_penalty_total
    utilization_pct = _round_scale((total_load / budget) * 100.0, 100.0) if budget > 0.0 else 0.0
    overloaded = total_load > budget
    recovery_ratio = _round_scale(recovery_min / total_min, 10000.0) if total_min > 0.0 else 0.0
    recovery_bottleneck = overloaded or (total_min >= 90.0 and recovery_ratio < 0.15)
    ok = (not overloaded) and (not recovery_bottleneck)

    return {
        "ok": ok,
        "task_count": task_count,
        "switch_count": switch_count,
        "switch_penalty_total": _round_scale(switch_penalty_total, 10000.0),
        "raw_load": _round_scale(raw_load, 10000.0),
        "total_load": _round_scale(total_load, 10000.0),
        "budget_limit": _round_scale(budget, 10000.0),
        "utilization_pct": utilization_pct,
        "overloaded": overloaded,
        "recovery_minutes": _round_scale(recovery_min, 10000.0),
        "recovery_ratio": recovery_ratio,
        "recovery_bottleneck": recovery_bottleneck,
        "task_breakdown": breakdown,
    }


def schedule_chronos_atp(
    tasks: Sequence[Mapping[str, Any]],
    chronotype: str = "intermediate",
    active_cap: int = 3,
) -> dict[str, Any]:
    chrono_raw = str(chronotype or "intermediate").strip().lower()
    chrono = chrono_raw if chrono_raw in {"lark", "owl"} else "intermediate"
    cap = max(1, _as_int(active_cap, 3))

    block_labels = ["09:00-10:30", "10:30-12:00", "14:00-15:30", "16:00-17:30"]
    if chrono == "lark":
        peak_blocks, rebound_blocks, trough_blocks = [0, 1], [3], [2]
    elif chrono == "owl":
        peak_blocks, rebound_blocks, trough_blocks = [2, 3], [0], [1]
    else:
        peak_blocks, rebound_blocks, trough_blocks = [1, 2], [0], [3]

    norm_tasks: list[tuple[int, str, str]] = []
    for item in tasks:
        tid = str(item.get("id", "")).strip()
        cat_raw = str(item.get("category", "routine") or "routine").strip().lower()
        cat = cat_raw if cat_raw in {"analytical", "creative", "routine"} else "routine"
        prio = _as_int(item.get("priority"), 1)
        norm_tasks.append((prio, tid, cat))

    norm_tasks.sort(key=lambda t: (-t[0], t[1]))

    used_blocks = [False, False, False, False]
    scheduled: list[dict[str, Any]] = []
    deferred: list[str] = []

    for idx, (_, tid, cat) in enumerate(norm_tasks):
        if idx >= cap:
            deferred.append(tid)
            continue
        if cat == "analytical":
            prefs = [peak_blocks[0], peak_blocks[1], rebound_blocks[0], trough_blocks[0]]
        elif cat == "creative":
            prefs = [rebound_blocks[0], peak_blocks[0], peak_blocks[1], trough_blocks[0]]
        else:
            prefs = [trough_blocks[0], rebound_blocks[0], peak_blocks[1], peak_blocks[0]]

        chosen = prefs[0]
        for b in prefs:
            if not used_blocks[b]:
                chosen = b
                used_blocks[b] = True
                break

        if chosen in peak_blocks:
            phase = "catabolic_peak"
        elif chosen in rebound_blocks:
            phase = "anabolic_rebound"
        else:
            phase = "ultradian_trough"

        scheduled.append(
            {
                "id": tid,
                "category": cat,
                "block_index": chosen,
                "block_label": block_labels[chosen],
                "phase": phase,
            }
        )

    return {
        "ok": len(deferred) == 0,
        "chronotype": chrono,
        "active_cap": cap,
        "scheduled_count": len(scheduled),
        "deferred_count": len(deferred),
        "scheduled": scheduled,
        "deferred": deferred,
    }


def ignite_zeigarnik_microstep(tasks: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    candidates: list[tuple[float, str, str, str]] = []
    for item in tasks:
        tid = str(item.get("id", "")).strip()
        title = str(item.get("title", tid) or tid).strip()
        friction = _as_float(item.get("friction"), 5.0)
        impact = _as_float(item.get("impact"), 5.0)
        first_step = str(item.get("first_step", "")).strip()
        score = impact - 0.5 * friction
        candidates.append((score, tid, title, first_step))

    total = len(candidates)
    candidates.sort(key=lambda c: (-c[0], c[1]))
    if not candidates:
        return {
            "ok": False,
            "selected_id": None,
            "microstep": "",
            "duration_minutes": 2,
            "collapsed_from_count": 0,
        }
    _, tid, title, first_step = candidates[0]
    microstep = first_step if first_step else f"Open workspace and draft 2-minute skeleton for '{title}'"
    return {
        "ok": True,
        "selected_id": tid,
        "microstep": microstep,
        "duration_minutes": 2,
        "collapsed_from_count": total,
    }


def archive_peak_end(
    events: Sequence[Mapping[str, Any]],
    markdown_text: str = "",
) -> dict[str, Any]:
    norm_events: list[tuple[int, int, str, float]] = []
    for idx, item in enumerate(events):
        label = str(item.get("label", "")).strip()
        valence = _as_float(item.get("valence"), 0.0)
        order = _as_int(item.get("order"), idx)
        norm_events.append((order, idx, label, valence))

    norm_events.sort(key=lambda e: (e[0], e[1]))
    peak_ev = (
        max(norm_events, key=lambda e: (abs(e[3]), -e[0], -e[1])) if norm_events else None
    )
    end_ev = norm_events[-1] if norm_events else None
    peak_end_score = (
        _round_scale((peak_ev[3] + end_ev[3]) / 2.0, 10000.0)
        if (peak_ev is not None and end_ev is not None)
        else 0.0
    )

    def _make_ev(ev: tuple[int, int, str, float] | None) -> dict[str, Any] | None:
        if ev is None:
            return None
        return {
            "label": ev[2],
            "valence": _round_scale(ev[3], 10000.0),
            "order": ev[0],
        }

    sq3r: list[dict[str, Any]] = []
    for line in (markdown_text or "").splitlines():
        trimmed = line.strip()
        if trimmed.startswith("#"):
            level = 0
            for ch in trimmed:
                if ch == "#":
                    level += 1
                else:
                    break
            if 1 <= level <= 6:
                heading = trimmed[level:].strip()
                if heading:
                    sq3r.append(
                        {
                            "level": level,
                            "heading": heading,
                            "question": f"What is {heading}?",
                        }
                    )

    return {
        "ok": True,
        "event_count": len(norm_events),
        "peak_event": _make_ev(peak_ev),
        "end_event": _make_ev(end_ev),
        "peak_end_score": peak_end_score,
        "sq3r_skeleton": sq3r,
    }
