"""Typed data models for cogload-chronos-htop."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class CognitiveTask:
    """A task with duration, complexity, category, and priority."""

    id: str
    duration_min: float = 30.0
    complexity: float = 2.0
    category: str = "routine"
    priority: int = 1
    title: str = ""
    friction: float = 5.0
    impact: float = 5.0
    first_step: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class PeakEndEvent:
    """An emotional/cognitive valence event for Kahneman Peak-End logging."""

    label: str
    valence: float = 0.0
    order: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
