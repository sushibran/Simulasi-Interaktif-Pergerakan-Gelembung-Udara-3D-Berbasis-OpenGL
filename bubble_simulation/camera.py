from __future__ import annotations

import math
from dataclasses import dataclass, field

from OpenGL.GL import glLoadIdentity, glMatrixMode
from OpenGL.GLU import gluLookAt
from OpenGL.GL import GL_MODELVIEW


def _clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(value, maximum))


@dataclass
class OrbitCamera:
    distance: float
    yaw: float
    pitch: float
    target: list[float] = field(default_factory=lambda: [0.0, 0.2, 0.0])
    min_distance: float = 5.5
    max_distance: float = 20.0

    @property
    def position(self) -> tuple[float, float, float]:
        yaw_radians = math.radians(self.yaw)
        pitch_radians = math.radians(self.pitch)
        horizontal = self.distance * math.cos(pitch_radians)

        x = self.target[0] + horizontal * math.sin(yaw_radians)
        y = self.target[1] + self.distance * math.sin(pitch_radians)
        z = self.target[2] + horizontal * math.cos(yaw_radians)
        return x, y, z

    def rotate(self, delta_yaw: float, delta_pitch: float) -> None:
        self.yaw += delta_yaw
        self.pitch = _clamp(self.pitch + delta_pitch, -15.0, 75.0)

    def zoom(self, delta: float) -> None:
        self.distance = _clamp(self.distance + delta, self.min_distance, self.max_distance)

    def apply(self) -> None:
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        camera_x, camera_y, camera_z = self.position
        target_x, target_y, target_z = self.target
        gluLookAt(
            camera_x,
            camera_y,
            camera_z,
            target_x,
            target_y,
            target_z,
            0.0,
            1.0,
            0.0,
        )

