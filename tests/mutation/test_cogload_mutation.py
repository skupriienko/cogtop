"""Mutation-sensitivity tests for cogload-chronos-htop."""
from __future__ import annotations

from cogload_chronos_htop import profile_cognitive_load, schedule_chronos_atp


def test_mutation_overload_and_recovery_bottleneck() -> None:
    clean = [
        {"id": "t1", "duration_min": 60, "complexity": 2, "category": "analytical"},
        {"id": "r1", "duration_min": 30, "complexity": 1, "category": "recovery"},
    ]
    assert profile_cognitive_load(clean, budget_limit=100.0)["ok"] is True

    # Mutate: remove recovery -> recovery bottleneck triggers
    no_rec = [
        {"id": "t1", "duration_min": 120, "complexity": 2, "category": "analytical"},
    ]
    res = profile_cognitive_load(no_rec, budget_limit=100.0)
    assert res["recovery_bottleneck"] is True
    assert res["ok"] is False


def test_mutation_focus3_cap_violation() -> None:
    three = [{"id": f"t{i}", "category": "routine", "priority": i} for i in range(3)]
    assert schedule_chronos_atp(three, active_cap=3)["ok"] is True

    four = [{"id": f"t{i}", "category": "routine", "priority": i} for i in range(4)]
    res = schedule_chronos_atp(four, active_cap=3)
    assert res["ok"] is False
    assert res["deferred_count"] == 1
