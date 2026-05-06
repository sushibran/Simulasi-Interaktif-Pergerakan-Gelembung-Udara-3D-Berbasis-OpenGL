from __future__ import annotations

import math
import random
from dataclasses import dataclass


def _clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(value, maximum))


@dataclass
class Bubble:
    room_half_width: float
    room_half_height: float
    room_half_depth: float

    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    radius: float = 0.1
    base_x: float = 0.0
    base_z: float = 0.0
    speed: float = 1.0
    age: float = 0.0
    initial_radius: float = 0.1
    growth_factor: float = 0.4
    wobble_amplitude_x: float = 0.1
    wobble_amplitude_z: float = 0.1
    wobble_frequency: float = 1.0
    phase_x: float = 0.0
    phase_z: float = 0.0
    drift_x: float = 0.0
    drift_z: float = 0.0
    alpha: float = 0.3
    surface_y: float = 4.0
    spawn_y: float = -4.0

    def respawn(
        self,
        rng: random.Random,
        wobble_multiplier: float,
        growth_multiplier: float,
        scatter: bool = False,
    ) -> None:
        progress = rng.uniform(0.0, 0.92) if scatter else 0.0

        self.age = rng.uniform(0.0, 5.5) if scatter else 0.0
        self.initial_radius = rng.uniform(0.08, 0.18)
        self.radius = self.initial_radius
        self.speed = rng.uniform(0.75, 1.6)
        self.growth_factor = rng.uniform(0.30, 0.80)
        self.wobble_amplitude_x = rng.uniform(0.06, 0.28)
        self.wobble_amplitude_z = rng.uniform(0.06, 0.28)
        self.wobble_frequency = rng.uniform(1.2, 2.6)
        self.phase_x = rng.uniform(0.0, math.tau)
        self.phase_z = rng.uniform(0.0, math.tau)
        self.drift_x = rng.uniform(-0.05, 0.05)
        self.drift_z = rng.uniform(-0.05, 0.05)
        self.alpha = rng.uniform(0.22, 0.42)

        horizontal_margin = 0.55
        self.base_x = rng.uniform(
            -self.room_half_width + horizontal_margin,
            self.room_half_width - horizontal_margin,
        )
        self.base_z = rng.uniform(
            -self.room_half_depth + horizontal_margin,
            self.room_half_depth - horizontal_margin,
        )
        self.spawn_y = -self.room_half_height - rng.uniform(0.25, 1.00)
        self.surface_y = self.room_half_height - rng.uniform(0.10, 0.45)
        self.y = self.spawn_y + progress * (self.surface_y - self.spawn_y)

        self.sync(wobble_multiplier, growth_multiplier)

    @property
    def position(self) -> tuple[float, float, float]:
        return self.x, self.y, self.z

    def update(
        self,
        delta_time: float,
        speed_multiplier: float,
        wobble_multiplier: float,
        growth_multiplier: float,
    ) -> bool:
        self.age += delta_time
        self.y += self.speed * speed_multiplier * delta_time
        self._refresh_shape(wobble_multiplier, growth_multiplier)
        return self.y + self.radius >= self.surface_y

    def sync(self, wobble_multiplier: float, growth_multiplier: float) -> None:
        self._refresh_shape(wobble_multiplier, growth_multiplier)

    def _refresh_shape(self, wobble_multiplier: float, growth_multiplier: float) -> None:
        span = max(self.surface_y - self.spawn_y, 1e-5)
        progress = _clamp((self.y - self.spawn_y) / span, 0.0, 1.0)

        self.radius = self.initial_radius * (1.0 + (self.growth_factor * growth_multiplier) * progress)
        self.x = self.base_x + self.drift_x * self.age
        self.z = self.base_z + self.drift_z * self.age
        self.x += (self.wobble_amplitude_x * wobble_multiplier) * math.sin(
            self.age * self.wobble_frequency + self.phase_x
        )
        self.z += (self.wobble_amplitude_z * wobble_multiplier) * math.cos(
            self.age * (self.wobble_frequency * 0.92) + self.phase_z
        )

        margin = self.radius + 0.15
        self.x = _clamp(self.x, -self.room_half_width + margin, self.room_half_width - margin)
        self.z = _clamp(self.z, -self.room_half_depth + margin, self.room_half_depth - margin)
