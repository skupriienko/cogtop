"""Unit tests for cogtop."""

from __future__ import annotations

from cogtop import (
    CognitiveTask,
    PeakEndEvent,
    archive_peak_end,
    audit_daily_plan,
    ignite_zeigarnik_microstep,
    ping_raw,
    profile_cognitive_load,
    run_doctor,
    schedule_chronos_atp,
    using_rust_backend,
)


def test_rust_backend_and_profile_parity() -> None:
    assert using_rust_backend()
    ping_res = ping_raw(backend="rust")
    assert ping_res["pong"] is True
    assert ping_res["forbid_unsafe"] is True

    tasks = [
        CognitiveTask(
            id="t1", duration_min=60, complexity=3, category="analytical", priority=3
        ).to_dict(),
        CognitiveTask(
            id="t2", duration_min=30, complexity=2, category="recovery", priority=1
        ).to_dict(),
        CognitiveTask(
            id="t3", duration_min=30, complexity=2, category="creative", priority=2
        ).to_dict(),
    ]
    r_res = profile_cognitive_load(tasks, budget_limit=100.0, backend="rust")
    p_res = profile_cognitive_load(tasks, budget_limit=100.0, backend="python")
    assert r_res == p_res
    assert r_res["switch_count"] == 1
    assert r_res["overloaded"] is False


def test_chronos_atp_and_focus3_cap() -> None:
    tasks = [
        {"id": "t1", "category": "analytical", "priority": 5},
        {"id": "t2", "category": "creative", "priority": 4},
        {"id": "t3", "category": "routine", "priority": 3},
        {"id": "t4", "category": "routine", "priority": 1},
    ]
    r_res = schedule_chronos_atp(tasks, chronotype="lark", active_cap=3, backend="rust")
    p_res = schedule_chronos_atp(tasks, chronotype="lark", active_cap=3, backend="python")
    assert r_res == p_res
    assert r_res["scheduled_count"] == 3
    assert r_res["deferred"] == ["t4"]
    assert r_res["ok"] is False


def test_zeigarnik_and_peak_end_and_audit() -> None:
    tasks = [
        {"id": "a", "title": "Draft ADR", "friction": 2, "impact": 9},
        {"id": "b", "title": "Cleanup", "friction": 8, "impact": 4},
    ]
    assert ignite_zeigarnik_microstep(tasks, backend="rust") == ignite_zeigarnik_microstep(
        tasks, backend="python"
    )
    ig = ignite_zeigarnik_microstep(tasks, backend="rust")
    assert ig["selected_id"] == "a"
    assert ig["duration_minutes"] == 2

    events = [
        PeakEndEvent(label="start", valence=2.0, order=1).to_dict(),
        PeakEndEvent(label="breakthrough", valence=9.0, order=2).to_dict(),
        PeakEndEvent(label="wrapup", valence=5.0, order=3).to_dict(),
    ]
    md = "# Daily Log\n## Insights\n### Action Items"
    r_arch = archive_peak_end(events, markdown_text=md, backend="rust")
    p_arch = archive_peak_end(events, markdown_text=md, backend="python")
    assert r_arch == p_arch
    assert r_arch["peak_end_score"] == 7.0
    assert len(r_arch["sq3r_skeleton"]) == 3

    assert run_doctor()["parity_ok"] is True
    plan = {"tasks": tasks, "events": events, "chronotype": "owl", "markdown_text": md}
    assert audit_daily_plan(plan, backend="rust") == audit_daily_plan(plan, backend="python")
