"""Runnable quickstart example for cogtop."""

from __future__ import annotations

import json

from cogtop import (
    ignite_zeigarnik_microstep,
    profile_cognitive_load,
    run_doctor,
    schedule_chronos_atp,
)


def main() -> None:
    tasks = [
        {
            "id": "t1",
            "title": "Refactor parser",
            "duration_min": 45,
            "complexity": 3,
            "category": "analytical",
        },
        {
            "id": "t2",
            "title": "Triage inbox",
            "duration_min": 15,
            "complexity": 1,
            "category": "routine",
        },
        {
            "id": "t3",
            "title": "Write integration tests",
            "duration_min": 30,
            "complexity": 2,
            "category": "creative",
        },
    ]
    doctor = run_doctor()
    load = profile_cognitive_load(tasks)
    schedule = schedule_chronos_atp(tasks, chronotype="intermediate", active_cap=3)
    microstep = ignite_zeigarnik_microstep(tasks)

    print(
        json.dumps(
            {
                "doctor": doctor,
                "load_summary": {
                    "total_load": load.get("total_load"),
                    "switch_count": load.get("switch_count"),
                    "over_budget": load.get("over_budget"),
                },
                "blocks": len(schedule.get("blocks", [])),
                "zeigarnik_microstep": microstep,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
