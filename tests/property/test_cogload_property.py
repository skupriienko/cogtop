"""Property-based tests (Hypothesis) verifying Rust/Python parity."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from cogtop import (
    archive_peak_end,
    ignite_zeigarnik_microstep,
    profile_cognitive_load,
    schedule_chronos_atp,
)


@given(
    tasks=st.lists(
        st.fixed_dictionaries(
            {
                "id": st.sampled_from(["t1", "t2", "t3", "t4"]),
                "duration_min": st.floats(
                    min_value=5.0, max_value=120.0, allow_nan=False, allow_infinity=False
                ),
                "complexity": st.integers(min_value=1, max_value=5),
                "category": st.sampled_from(["analytical", "creative", "routine", "recovery"]),
                "priority": st.integers(min_value=1, max_value=5),
                "friction": st.integers(min_value=1, max_value=10),
                "impact": st.integers(min_value=1, max_value=10),
            }
        ),
        min_size=0,
        max_size=5,
    ),
    chronotype=st.sampled_from(["lark", "intermediate", "owl"]),
)
@settings(max_examples=40, deadline=None)
def test_property_load_schedule_ignite_parity(
    tasks: list[dict[str, object]],
    chronotype: str,
) -> None:
    assert profile_cognitive_load(tasks, backend="rust") == profile_cognitive_load(
        tasks, backend="python"
    )
    assert schedule_chronos_atp(
        tasks, chronotype=chronotype, backend="rust"
    ) == schedule_chronos_atp(tasks, chronotype=chronotype, backend="python")
    assert ignite_zeigarnik_microstep(tasks, backend="rust") == ignite_zeigarnik_microstep(
        tasks, backend="python"
    )


@given(
    events=st.lists(
        st.fixed_dictionaries(
            {
                "label": st.sampled_from(["a", "b", "c"]),
                "valence": st.floats(
                    min_value=-10.0, max_value=10.0, allow_nan=False, allow_infinity=False
                ),
                "order": st.integers(min_value=0, max_value=10),
            }
        ),
        min_size=0,
        max_size=5,
    )
)
@settings(max_examples=30, deadline=None)
def test_property_peak_end_parity(events: list[dict[str, object]]) -> None:
    md = "# Title\n## Section"
    assert archive_peak_end(events, markdown_text=md, backend="rust") == archive_peak_end(
        events, markdown_text=md, backend="python"
    )
