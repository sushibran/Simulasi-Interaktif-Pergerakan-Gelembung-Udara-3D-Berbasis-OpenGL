from __future__ import annotations

import math
import random
from dataclasses import dataclass


def _clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(value, maximum))


@dataclass
class Bubble:
    ocean_floor_y: float
    ocean_surface_y: float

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
    vent_center_x: float = 0.0
    vent_center_z: float = 0.0
    lateral_limit: float = 1.8

    def respawn(
        self,
        rng: random.Random,
        emitter: tuple[float, float, float, float],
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

        emitter_x, emitter_z, spawn_radius, drift_radius = emitter
        spawn_angle = rng.uniform(0.0, math.tau)
        spawn_distance = spawn_radius * math.sqrt(rng.random())

        self.vent_center_x = emitter_x
        self.vent_center_z = emitter_z
        self.lateral_limit = drift_radius + rng.uniform(0.35, 0.75)
        self.base_x = emitter_x + math.cos(spawn_angle) * spawn_distance
        self.base_z = emitter_z + math.sin(spawn_angle) * spawn_distance
        self.spawn_y = self.ocean_floor_y + rng.uniform(0.18, 0.90)
        self.surface_y = self.ocean_surface_y - rng.uniform(0.35, 1.40)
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

        limit = self.lateral_limit + self.radius + 0.20
        offset_x = self.x - self.vent_center_x
        offset_z = self.z - self.vent_center_z
        distance = math.hypot(offset_x, offset_z)

        if distance > limit and distance > 1e-5:
            scale = limit / distance
            self.x = self.vent_center_x + offset_x * scale
            self.z = self.vent_center_z + offset_z * scale

@dataclass
class BurstParticle:
    x: float
    y: float
    z: float
    vx: float
    vy: float
    vz: float
    radius: float
    age: float
    lifetime: float
    alpha: float
    phase: float

    @classmethod
    def create_from_bubble(cls, bubble: Bubble, rng: random.Random) -> "BurstParticle":
        angle = rng.uniform(0.0, math.tau)
        spread = rng.uniform(0.35, 1.15)

        return cls(
            x=bubble.x,
            y=bubble.y,
            z=bubble.z,
            vx=math.cos(angle) * spread,
            vy=rng.uniform(0.10, 0.55),
            vz=math.sin(angle) * spread,
            radius=rng.uniform(0.025, 0.065),
            age=0.0,
            lifetime=rng.uniform(0.35, 0.75),
            alpha=rng.uniform(0.28, 0.50),
            phase=rng.uniform(0.0, math.tau),
        )

    def update(self, delta_time: float) -> bool:
        self.age += delta_time

        self.x += self.vx * delta_time
        self.y += self.vy * delta_time
        self.z += self.vz * delta_time

        # gerakan kecil agar partikel pecahan tidak terlalu kaku
        self.x += math.sin(self.age * 12.0 + self.phase) * 0.012
        self.z += math.cos(self.age * 10.0 + self.phase) * 0.012

        return self.age >= self.lifetime

    @property
    def current_alpha(self) -> float:
        progress = _clamp(self.age / max(self.lifetime, 1e-5), 0.0, 1.0)
        return self.alpha * (1.0 - progress)