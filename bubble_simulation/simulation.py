from __future__ import annotations

import random
from dataclasses import dataclass, field

from .bubble import Bubble
from .config import (
    DEFAULT_BUBBLE_COUNT,
    MAX_BUBBLE_COUNT,
    MIN_BUBBLE_COUNT,
    ROOM_HALF_DEPTH,
    ROOM_HALF_HEIGHT,
    ROOM_HALF_WIDTH,
)


def _clamp(value: int, minimum: int, maximum: int) -> int:
    return max(minimum, min(value, maximum))


def _clamp_float(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(value, maximum))


@dataclass
class SimulationParameters:
    speed_multiplier: float = 1.0
    wobble_multiplier: float = 1.0
    growth_multiplier: float = 1.0


@dataclass
class BubbleSimulation:
    bubble_count: int = DEFAULT_BUBBLE_COUNT
    paused: bool = False
    parameters: SimulationParameters = field(default_factory=SimulationParameters)
    bubbles: list[Bubble] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.rng = random.Random()
        self.bubble_count = _clamp(self.bubble_count, MIN_BUBBLE_COUNT, MAX_BUBBLE_COUNT)
        self.reset()

    def reset(self) -> None:
        self.bubbles.clear()
        for _ in range(self.bubble_count):
            self.bubbles.append(self._create_bubble(scatter=True))

    def set_bubble_count(self, new_count: int) -> None:
        self.bubble_count = _clamp(new_count, MIN_BUBBLE_COUNT, MAX_BUBBLE_COUNT)
        current_count = len(self.bubbles)

        if current_count < self.bubble_count:
            for _ in range(self.bubble_count - current_count):
                self.bubbles.append(self._create_bubble(scatter=True))
        elif current_count > self.bubble_count:
            del self.bubbles[self.bubble_count :]

    def update(self, delta_time: float) -> None:
        if self.paused:
            return

        for bubble in self.bubbles:
            expired = bubble.update(
                delta_time,
                self.parameters.speed_multiplier,
                self.parameters.wobble_multiplier,
                self.parameters.growth_multiplier,
            )
            if expired:
                bubble.respawn(
                    self.rng,
                    self.parameters.wobble_multiplier,
                    self.parameters.growth_multiplier,
                )

    def toggle_pause(self) -> None:
        self.paused = not self.paused

    def adjust_parameter(self, name: str, delta: float) -> None:
        if name == "speed_multiplier":
            self.parameters.speed_multiplier = _clamp_float(
                self.parameters.speed_multiplier + delta,
                0.4,
                2.4,
            )
        elif name == "wobble_multiplier":
            self.parameters.wobble_multiplier = _clamp_float(
                self.parameters.wobble_multiplier + delta,
                0.3,
                2.2,
            )
        elif name == "growth_multiplier":
            self.parameters.growth_multiplier = _clamp_float(
                self.parameters.growth_multiplier + delta,
                0.3,
                2.2,
            )
        self.sync_bubbles()

    def sync_bubbles(self) -> None:
        for bubble in self.bubbles:
            bubble.sync(
                self.parameters.wobble_multiplier,
                self.parameters.growth_multiplier,
            )

    def _create_bubble(self, scatter: bool) -> Bubble:
        bubble = Bubble(
            room_half_width=ROOM_HALF_WIDTH,
            room_half_height=ROOM_HALF_HEIGHT,
            room_half_depth=ROOM_HALF_DEPTH,
        )
        bubble.respawn(
            self.rng,
            self.parameters.wobble_multiplier,
            self.parameters.growth_multiplier,
            scatter=scatter,
        )
        return bubble
