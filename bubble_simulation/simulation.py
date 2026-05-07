from __future__ import annotations

import random
from dataclasses import dataclass, field

from .bubble import Bubble, BurstParticle
from .config import (
    BUBBLE_EMITTER_LAYOUT,
    DEFAULT_BUBBLE_COUNT,
    MAX_BUBBLE_COUNT,
    MIN_BUBBLE_COUNT,
    OCEAN_FLOOR_Y,
    OCEAN_SURFACE_Y,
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


@dataclass(frozen=True)
class BubbleEmitter:
    x: float
    z: float
    spawn_radius: float
    drift_radius: float


@dataclass
class BubbleSimulation:
    bubble_count: int = DEFAULT_BUBBLE_COUNT
    paused: bool = False
    parameters: SimulationParameters = field(default_factory=SimulationParameters)
    emitters: list[BubbleEmitter] = field(default_factory=list)
    bubbles: list[Bubble] = field(default_factory=list)
    bursts: list[BurstParticle] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.rng = random.Random()
        self.emitters = [BubbleEmitter(*layout) for layout in BUBBLE_EMITTER_LAYOUT]
        self.bubble_count = _clamp(self.bubble_count, MIN_BUBBLE_COUNT, MAX_BUBBLE_COUNT)
        self.reset()

    def reset(self) -> None:
        self.bubbles.clear()
        self.bursts.clear()

        for _ in range(self.bubble_count):
            self.bubbles.append(self._create_bubble(scatter=True))

    def set_bubble_count(self, new_count: int) -> None:
        self.bubble_count = _clamp(new_count, MIN_BUBBLE_COUNT, MAX_BUBBLE_COUNT)
        current_count = len(self.bubbles)

        if current_count < self.bubble_count:
            for _ in range(self.bubble_count - current_count):
                self.bubbles.append(self._create_bubble(scatter=True))
        elif current_count > self.bubble_count:
            del self.bubbles[self.bubble_count:]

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
                self._create_burst_from_bubble(bubble)

                bubble.respawn(
                    self.rng,
                    self._pick_emitter(),
                    self.parameters.wobble_multiplier,
                    self.parameters.growth_multiplier,
                )

        self._update_bursts(delta_time)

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

    def _create_burst_from_bubble(self, bubble: Bubble) -> None:
        particle_count = self.rng.randint(6, 12)

        for _ in range(particle_count):
            self.bursts.append(
                BurstParticle.create_from_bubble(bubble, self.rng)
            )

        # Batasi jumlah partikel agar program tetap ringan
        if len(self.bursts) > 240:
            del self.bursts[:-240]

    def _update_bursts(self, delta_time: float) -> None:
        self.bursts = [
            particle
            for particle in self.bursts
            if not particle.update(delta_time)
        ]

    def _create_bubble(self, scatter: bool) -> Bubble:
        bubble = Bubble(
            ocean_floor_y=OCEAN_FLOOR_Y,
            ocean_surface_y=OCEAN_SURFACE_Y,
        )

        bubble.respawn(
            self.rng,
            self._pick_emitter(),
            self.parameters.wobble_multiplier,
            self.parameters.growth_multiplier,
            scatter=scatter,
        )

        return bubble

    def _pick_emitter(self) -> tuple[float, float, float, float]:
        emitter = self.rng.choice(self.emitters)
        return (
            emitter.x,
            emitter.z,
            emitter.spawn_radius,
            emitter.drift_radius,
        )