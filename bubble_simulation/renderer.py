from __future__ import annotations

import math

from OpenGL.GL import (
    GL_AMBIENT,
    GL_AMBIENT_AND_DIFFUSE,
    GL_BLEND,
    GL_COLOR_BUFFER_BIT,
    GL_COLOR_MATERIAL,
    GL_DEPTH_BUFFER_BIT,
    GL_DEPTH_TEST,
    GL_DIFFUSE,
    GL_EXP2,
    GL_FALSE,
    GL_FOG,
    GL_FOG_COLOR,
    GL_FOG_DENSITY,
    GL_FOG_HINT,
    GL_FOG_MODE,
    GL_FRONT_AND_BACK,
    GL_LEQUAL,
    GL_LIGHT0,
    GL_LIGHT1,
    GL_LIGHTING,
    GL_LIGHT_MODEL_AMBIENT,
    GL_MODELVIEW,
    GL_NICEST,
    GL_NORMALIZE,
    GL_ONE_MINUS_SRC_ALPHA,
    GL_POSITION,
    GL_PROJECTION,
    GL_QUADS,
    GL_TRIANGLES,
    GL_SHININESS,
    GL_SMOOTH,
    GL_SPECULAR,
    GL_SRC_ALPHA,
    GL_TRUE,
    glBegin,
    glBlendFunc,
    glClear,
    glClearColor,
    glColor4f,
    glColorMaterial,
    glDepthFunc,
    glDepthMask,
    glDisable,
    glEnable,
    glEnd,
    glFogf,
    glFogfv,
    glFogi,
    glHint,
    glLightModelfv,
    glLightfv,
    glLineWidth,
    glLoadIdentity,
    glMaterialf,
    glMaterialfv,
    glMatrixMode,
    glPopMatrix,
    glPushMatrix,
    glRotatef,
    glScalef,
    glShadeModel,
    glTranslatef,
    glVertex3f,
    glViewport,
)
from OpenGL.GLU import GLU_SMOOTH, gluNewQuadric, gluPerspective, gluQuadricNormals, gluSphere

from .camera import OrbitCamera
from .config import (
    CLEAR_COLOR,
    FOG_COLOR,
    OCEAN_FLOOR_Y,
    OCEAN_SCENE_RADIUS,
    OCEAN_SURFACE_Y,
    SEABED_SIZE,
)
from .simulation import BubbleSimulation


class SceneRenderer:
    def __init__(self) -> None:
        self.fog_enabled = True
        self._time = 0.0
        self._bubble_quadric = gluNewQuadric()
        self._rock_quadric = gluNewQuadric()
        gluQuadricNormals(self._bubble_quadric, GLU_SMOOTH)
        gluQuadricNormals(self._rock_quadric, GLU_SMOOTH)

    def initialize(self, width: int, height: int) -> None:
        glClearColor(*CLEAR_COLOR)
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        glEnable(GL_NORMALIZE)
        glShadeModel(GL_SMOOTH)

        self._configure_lighting()
        self._configure_fog()
        self.resize(width, height)

    def resize(self, width: int, height: int) -> None:
        safe_height = max(1, height)
        glViewport(0, 0, width, safe_height)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(46.0, width / safe_height, 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)

    def set_fog_enabled(self, enabled: bool) -> None:
        self.fog_enabled = enabled
        if enabled:
            glEnable(GL_FOG)
        else:
            glDisable(GL_FOG)

    def render(self, simulation: BubbleSimulation, camera: OrbitCamera, delta_time: float) -> None:
        self._time += delta_time
        glEnable(GL_DEPTH_TEST)
        self.set_fog_enabled(self.fog_enabled)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        camera.apply()

        self._draw_seabed()
        self._draw_caustics()
        self._draw_vent_fields(simulation)
        self._draw_kelp_fields(simulation)
        self._draw_mini_whales()
        self._draw_surface_glow()
        self._draw_light_shafts()
        self._draw_water_particles()
        self._draw_bubbles(simulation, camera)
        self._draw_burst_particles(simulation)

    def _configure_lighting(self) -> None:
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glLightfv(GL_LIGHT0, GL_POSITION, (4.0, 9.5, 2.5, 1.0))
        glLightfv(GL_LIGHT0, GL_AMBIENT, (0.20, 0.28, 0.32, 1.0))
        glLightfv(GL_LIGHT0, GL_SPECULAR, (0.82, 0.90, 0.98, 1.0))
        glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.72, 0.86, 0.98, 1.0))

        glEnable(GL_LIGHT1)
        glLightfv(GL_LIGHT1, GL_POSITION, (-5.0, 1.8, -4.0, 1.0))
        glLightfv(GL_LIGHT1, GL_AMBIENT, (0.05, 0.09, 0.11, 1.0))
        glLightfv(GL_LIGHT1, GL_SPECULAR, (0.28, 0.36, 0.44, 1.0))
        glLightfv(GL_LIGHT1, GL_DIFFUSE, (0.16, 0.22, 0.28, 1.0))

        glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (0.12, 0.18, 0.22, 1.0))

    def _configure_fog(self) -> None:
        glFogi(GL_FOG_MODE, GL_EXP2)
        glFogfv(GL_FOG_COLOR, FOG_COLOR)
        glFogf(GL_FOG_DENSITY, 0.032)
        glHint(GL_FOG_HINT, GL_NICEST)
        self.set_fog_enabled(self.fog_enabled)

    def _draw_seabed(self) -> None:
        size = SEABED_SIZE
        floor_y = OCEAN_FLOOR_Y

        glDisable(GL_LIGHTING)
        glBegin(GL_QUADS)

        glColor4f(0.08, 0.18, 0.14, 1.0)
        glVertex3f(-size, floor_y, -size)
        glVertex3f(size, floor_y, -size)
        glColor4f(0.13, 0.26, 0.19, 1.0)
        glVertex3f(size, floor_y, size)
        glVertex3f(-size, floor_y, size)

        glColor4f(0.15, 0.24, 0.17, 0.95)
        glVertex3f(-size, floor_y + 0.02, -4.5)
        glVertex3f(size, floor_y + 0.02, -4.5)
        glColor4f(0.18, 0.28, 0.21, 0.95)
        glVertex3f(size, floor_y + 0.02, 1.0)
        glVertex3f(-size, floor_y + 0.02, 1.0)

        glColor4f(0.10, 0.20, 0.16, 0.92)
        glVertex3f(-size, floor_y + 0.03, 2.0)
        glVertex3f(size, floor_y + 0.03, 2.0)
        glColor4f(0.14, 0.25, 0.18, 0.92)
        glVertex3f(size, floor_y + 0.03, size)
        glVertex3f(-size, floor_y + 0.03, size)

        glEnd()

        glLineWidth(1.2)
        glBegin(GL_QUADS)
        for ridge_x, ridge_z, width, depth, alpha in (
            (-9.5, -7.0, 5.6, 1.0, 0.18),
            (6.0, -1.5, 6.3, 1.2, 0.14),
            (-2.0, 6.4, 8.5, 1.1, 0.10),
        ):
            glColor4f(0.28, 0.38, 0.26, alpha)
            glVertex3f(ridge_x - width, floor_y + 0.05, ridge_z - depth)
            glVertex3f(ridge_x + width, floor_y + 0.05, ridge_z - depth)
            glColor4f(0.20, 0.32, 0.22, alpha * 0.35)
            glVertex3f(ridge_x + width, floor_y + 0.05, ridge_z + depth)
            glVertex3f(ridge_x - width, floor_y + 0.05, ridge_z + depth)
        glEnd()

    def _draw_vent_fields(self, simulation: BubbleSimulation) -> None:
        glEnable(GL_LIGHTING)

        for index, emitter in enumerate(simulation.emitters):
            mound_radius = 0.9 + emitter.spawn_radius * 0.85
            self._draw_rock(
                emitter.x,
                OCEAN_FLOOR_Y + 0.35,
                emitter.z,
                mound_radius,
                0.42,
                mound_radius * 0.82,
                (0.24, 0.28, 0.26, 1.0),
                rotation=18.0 + index * 11.0,
            )
            self._draw_rock(
                emitter.x - 0.65,
                OCEAN_FLOOR_Y + 0.22,
                emitter.z + 0.48,
                0.46,
                0.24,
                0.40,
                (0.19, 0.22, 0.20, 1.0),
                rotation=42.0 + index * 9.0,
            )
            self._draw_rock(
                emitter.x + 0.78,
                OCEAN_FLOOR_Y + 0.18,
                emitter.z - 0.42,
                0.34,
                0.20,
                0.31,
                (0.17, 0.20, 0.18, 1.0),
                rotation=20.0 + index * 7.0,
            )
            self._draw_vent_glow(emitter.x, emitter.z, emitter.spawn_radius)

        for x, z, sx, sy, sz, rotation in (
            (-11.0, -5.5, 1.8, 0.7, 1.2, 22.0),
            (10.5, 3.0, 2.2, 0.9, 1.4, -18.0),
            (-6.5, 8.5, 1.1, 0.5, 0.9, 34.0),
        ):
            self._draw_rock(
                x,
                OCEAN_FLOOR_Y + sy * 0.65,
                z,
                sx,
                sy,
                sz,
                (0.18, 0.22, 0.21, 1.0),
                rotation=rotation,
            )

    def _draw_rock(
        self,
        x: float,
        y: float,
        z: float,
        sx: float,
        sy: float,
        sz: float,
        color: tuple[float, float, float, float],
        rotation: float,
    ) -> None:
        glPushMatrix()
        glTranslatef(x, y, z)
        glRotatef(rotation, 0.0, 1.0, 0.0)
        glScalef(sx, sy, sz)
        glColor4f(*color)
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.16, 0.18, 0.18, 1.0))
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 18.0)
        gluSphere(self._rock_quadric, 1.0, 18, 18)
        glPopMatrix()

    def _draw_vent_glow(self, x: float, z: float, radius: float) -> None:
        glDisable(GL_LIGHTING)
        glDepthMask(GL_FALSE)
        glPushMatrix()
        glTranslatef(x, OCEAN_FLOOR_Y + 0.03, z)
        glBegin(GL_QUADS)
        glColor4f(0.42, 0.86, 0.95, 0.16)
        glVertex3f(-radius, 0.0, -radius)
        glVertex3f(radius, 0.0, -radius)
        glColor4f(0.16, 0.52, 0.60, 0.00)
        glVertex3f(radius * 1.6, 0.0, radius * 1.6)
        glVertex3f(-radius * 1.6, 0.0, radius * 1.6)
        glEnd()
        glPopMatrix()
        glDepthMask(GL_TRUE)
        glEnable(GL_LIGHTING)

    def _draw_kelp_fields(self, simulation: BubbleSimulation) -> None:
        glDisable(GL_LIGHTING)

        for index, emitter in enumerate(simulation.emitters):
            base_x = emitter.x - 1.25
            base_z = emitter.z + 0.95
            self._draw_kelp_cluster(base_x, base_z, 2.4 + 0.2 * index, 18.0 + index * 7.0)
            self._draw_kelp_cluster(base_x + 1.1, base_z - 0.8, 2.0 + 0.15 * index, -22.0 - index * 5.0)

        for x, z, height, yaw in (
            (-8.5, 4.6, 2.8, 16.0),
            (8.8, -3.8, 2.2, -28.0),
            (1.6, 7.5, 2.5, 34.0),
        ):
            self._draw_kelp_cluster(x, z, height, yaw)

    def _draw_kelp_cluster(self, x: float, z: float, height: float, yaw: float) -> None:
        for offset_x, offset_z, blade_height, blade_yaw, bend in (
            (-0.18, 0.00, height, yaw, 0.22),
            (0.12, -0.10, height * 0.92, yaw + 18.0, 0.18),
            (0.05, 0.16, height * 0.84, yaw - 16.0, 0.24),
        ):
            self._draw_kelp_blade(x + offset_x, z + offset_z, blade_height, blade_yaw, bend)

    def _draw_kelp_blade(self, x: float, z: float, height: float, yaw: float, bend: float) -> None:
        segments = 4
        glPushMatrix()
        glTranslatef(x, OCEAN_FLOOR_Y + 0.10, z)
        glRotatef(yaw, 0.0, 1.0, 0.0)
        glBegin(GL_QUADS)

        for segment in range(segments):
            t0 = segment / segments
            t1 = (segment + 1) / segments
            y0 = t0 * height
            y1 = t1 * height
            width0 = 0.13 * (1.0 - 0.45 * t0)
            width1 = 0.13 * (1.0 - 0.45 * t1)
            sway0 = math.sin(t0 * math.pi * 0.9) * bend
            sway1 = math.sin(t1 * math.pi * 0.9) * bend * 1.25

            glColor4f(0.10 + 0.05 * t0, 0.34 + 0.12 * t0, 0.16 + 0.06 * t0, 0.88)
            glVertex3f(-width0 + sway0, y0, 0.0)
            glVertex3f(width0 + sway0, y0, 0.0)
            glColor4f(0.18 + 0.05 * t1, 0.52 + 0.12 * t1, 0.20 + 0.08 * t1, 0.72)
            glVertex3f(width1 + sway1, y1, 0.0)
            glVertex3f(-width1 + sway1, y1, 0.0)

        glEnd()
        glPopMatrix()

    def _draw_mini_whales(self) -> None:
        whale_data = (
            (-7.5, 3.2, -4.8, 0.85, 0.0),
            (5.8, 2.6, 4.2, 0.65, 2.8),
        )

        for base_x, base_y, base_z, scale, phase_offset in whale_data:
            phase = self._time * 0.38 + phase_offset

            swim_x = base_x + math.sin(phase) * 2.4
            swim_y = base_y + math.sin(phase * 1.3) * 0.22
            swim_z = base_z + math.cos(phase * 0.85) * 0.75

            yaw = math.sin(phase * 0.75) * 14.0
            tail_phase = phase * 6.0

            self._draw_single_mini_whale(
                swim_x,
                swim_y,
                swim_z,
                scale,
                yaw,
                tail_phase,
            )

    def _draw_single_mini_whale(
        self,
        x: float,
        y: float,
        z: float,
        scale: float,
        yaw: float,
        tail_phase: float,
    ) -> None:
        glEnable(GL_LIGHTING)

        glPushMatrix()
        glTranslatef(x, y, z)
        glRotatef(yaw, 0.0, 1.0, 0.0)
        glScalef(scale, scale, scale)

        # Badan paus
        glPushMatrix()
        glScalef(0.95, 0.32, 0.30)
        glColor4f(0.30, 0.52, 0.68, 0.96)
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.35, 0.48, 0.55, 1.0))
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 42.0)
        gluSphere(self._rock_quadric, 1.0, 22, 22)
        glPopMatrix()

        # Perut paus
        glDisable(GL_LIGHTING)
        glBegin(GL_TRIANGLES)
        glColor4f(0.72, 0.86, 0.90, 0.82)
        glVertex3f(-0.45, -0.28, 0.03)
        glVertex3f(0.55, -0.26, 0.03)
        glVertex3f(0.15, -0.03, 0.03)
        glEnd()

        # Ekor paus bergerak
        tail_sway = math.sin(tail_phase) * 0.18

        glBegin(GL_TRIANGLES)

        glColor4f(0.22, 0.43, 0.58, 0.94)

        # Pangkal ekor
        glVertex3f(-0.88, 0.00, 0.00)
        glVertex3f(-1.18, 0.09, 0.00 + tail_sway)
        glVertex3f(-1.18, -0.09, 0.00 - tail_sway)

        # Sirip ekor atas
        glVertex3f(-1.15, 0.02, 0.00)
        glVertex3f(-1.55, 0.34, 0.00 + tail_sway)
        glVertex3f(-1.36, 0.02, 0.00)

        # Sirip ekor bawah
        glVertex3f(-1.15, -0.02, 0.00)
        glVertex3f(-1.55, -0.34, 0.00 - tail_sway)
        glVertex3f(-1.36, -0.02, 0.00)

        # Sirip atas
        glColor4f(0.20, 0.38, 0.52, 0.90)
        glVertex3f(-0.10, 0.28, 0.00)
        glVertex3f(0.18, 0.62, 0.00)
        glVertex3f(0.36, 0.24, 0.00)

        # Sirip samping kiri
        glColor4f(0.24, 0.45, 0.60, 0.88)
        glVertex3f(0.10, -0.05, 0.24)
        glVertex3f(0.45, -0.28, 0.55)
        glVertex3f(0.35, -0.02, 0.20)

        # Sirip samping kanan
        glVertex3f(0.10, -0.05, -0.24)
        glVertex3f(0.45, -0.28, -0.55)
        glVertex3f(0.35, -0.02, -0.20)

        glEnd()
        glEnable(GL_LIGHTING)

        # Mata kiri
        glPushMatrix()
        glTranslatef(0.62, 0.08, 0.22)
        glScalef(0.035, 0.035, 0.035)
        glColor4f(0.02, 0.02, 0.02, 1.0)
        gluSphere(self._rock_quadric, 1.0, 8, 8)
        glPopMatrix()

        # Mata kanan
        glPushMatrix()
        glTranslatef(0.62, 0.08, -0.22)
        glScalef(0.035, 0.035, 0.035)
        glColor4f(0.02, 0.02, 0.02, 1.0)
        gluSphere(self._rock_quadric, 1.0, 8, 8)
        glPopMatrix()

        glPopMatrix()

    def _draw_caustics(self) -> None:
        glDisable(GL_LIGHTING)
        glDepthMask(GL_FALSE)

        y = OCEAN_FLOOR_Y + 0.045

        caustic_patches = (
            (-10.0, -6.8, 2.4, 0.9, 0.0),
            (-6.8, -2.6, 2.0, 0.8, 1.1),
            (-2.6, 2.0, 2.8, 1.0, 2.4),
            (2.2, -4.8, 2.2, 0.9, 3.2),
            (5.8, 1.8, 2.6, 1.0, 4.0),
            (9.2, -1.4, 2.0, 0.8, 5.1),
            (-1.2, 6.8, 2.4, 0.9, 6.0),
        )

        glBegin(GL_QUADS)

        for cx, cz, base_w, base_h, phase_offset in caustic_patches:
            phase = self._time * 1.15 + phase_offset

            drift_x = math.sin(phase * 0.8) * 0.25
            drift_z = math.cos(phase * 0.7) * 0.18

            width = base_w * (1.0 + 0.16 * math.sin(phase * 1.4))
            height = base_h * (1.0 + 0.14 * math.cos(phase * 1.2))

            alpha = 0.10 + 0.035 * math.sin(phase * 1.6)

            x0 = cx - width + drift_x
            x1 = cx + width + drift_x
            z0 = cz - height + drift_z
            z1 = cz + height + drift_z

            glColor4f(0.92, 1.00, 0.95, max(0.0, alpha))
            glVertex3f(x0, y, z0)
            glVertex3f(x1, y, z0)

            glColor4f(0.62, 0.88, 0.78, max(0.0, alpha * 0.22))
            glVertex3f(x1, y, z1)
            glVertex3f(x0, y, z1)

        glEnd()

        # tambahan garis cahaya tipis biar pola caustic lebih menarik
        streaks = (
            (-8.8, -4.8, 2.2, 0.18, 0.4),
            (-3.2, 1.2, 2.8, 0.16, 1.7),
            (3.6, -2.8, 2.5, 0.20, 2.8),
            (7.4, 3.2, 2.1, 0.15, 4.2),
        )

        glBegin(GL_QUADS)

        for cx, cz, length, thickness, phase_offset in streaks:
            phase = self._time * 1.35 + phase_offset

            sway = math.sin(phase) * 0.22
            alpha = 0.07 + 0.025 * math.cos(phase * 1.5)

            x0 = cx - length * 0.5
            x1 = cx + length * 0.5
            z0 = cz - thickness + sway
            z1 = cz + thickness + sway

            glColor4f(0.90, 1.00, 0.92, max(0.0, alpha))
            glVertex3f(x0, y + 0.002, z0)
            glVertex3f(x1, y + 0.002, z0)

            glColor4f(0.72, 0.92, 0.82, max(0.0, alpha * 0.15))
            glVertex3f(x1, y + 0.002, z1)
            glVertex3f(x0, y + 0.002, z1)

        glEnd()

        glDepthMask(GL_TRUE)

    def _surface_wave_y(self, x: float, z: float) -> float:
        wave_1 = math.sin((x * 0.55) + (self._time * 1.25)) * 0.10
        wave_2 = math.cos((z * 0.42) + (self._time * 0.95)) * 0.07
        wave_3 = math.sin((x + z) * 0.25 + self._time * 0.70) * 0.04

        return OCEAN_SURFACE_Y - 0.05 + wave_1 + wave_2 + wave_3

    def _draw_surface_glow(self) -> None:
        radius = OCEAN_SCENE_RADIUS
        steps = 18
        cell = (radius * 2.0) / steps

        glDisable(GL_LIGHTING)
        glDepthMask(GL_FALSE)

        glBegin(GL_QUADS)

        for ix in range(steps):
            for iz in range(steps):
                x0 = -radius + ix * cell
                x1 = x0 + cell
                z0 = -radius + iz * cell
                z1 = z0 + cell

                y00 = self._surface_wave_y(x0, z0)
                y10 = self._surface_wave_y(x1, z0)
                y11 = self._surface_wave_y(x1, z1)
                y01 = self._surface_wave_y(x0, z1)

                center_x = (x0 + x1) * 0.5
                center_z = (z0 + z1) * 0.5
                distance_from_center = math.hypot(center_x, center_z) / radius
                fade = max(0.0, 1.0 - distance_from_center * 0.65)

                glColor4f(0.60, 0.95, 1.00, 0.075 * fade)
                glVertex3f(x0, y00, z0)
                glVertex3f(x1, y10, z0)

                glColor4f(0.26, 0.62, 0.76, 0.035 * fade)
                glVertex3f(x1, y11, z1)
                glVertex3f(x0, y01, z1)

        glEnd()

        lower_y = OCEAN_SURFACE_Y - 0.90

        glBegin(GL_QUADS)

        glColor4f(0.18, 0.42, 0.54, 0.055)
        glVertex3f(-radius * 0.82, lower_y, -radius * 0.82)
        glVertex3f(radius * 0.82, lower_y, -radius * 0.82)

        glColor4f(0.10, 0.22, 0.32, 0.010)
        glVertex3f(radius * 0.82, lower_y, radius * 0.82)
        glVertex3f(-radius * 0.82, lower_y, radius * 0.82)

        glEnd()

        glDepthMask(GL_TRUE)

    def _draw_light_shafts(self) -> None:
        glDisable(GL_LIGHTING)
        glDepthMask(GL_FALSE)

        for index, (x, z, width, depth, yaw) in enumerate(
            (
            (-6.0, -2.0, 1.8, 11.5, 16.0),
            (-1.2, 2.6, 2.3, 10.0, -9.0),
            (3.8, -1.0, 1.7, 9.0, 12.0),
            (7.5, 3.0, 1.5, 8.5, -18.0),
            )
        ):
            phase = self._time * (0.22 + index * 0.03) + index * 1.7
            animated_x = x + math.sin(phase) * 0.32
            animated_z = z + math.cos(phase * 0.82) * 0.24
            animated_yaw = yaw + math.sin(phase * 0.70) * 5.5
            animated_width = width * (1.0 + math.sin(phase * 1.12) * 0.08)
            animated_depth = depth * (1.0 + math.cos(phase * 0.76) * 0.05)
            intensity = 0.92 + 0.16 * math.sin(phase * 1.35)
            self._draw_soft_light_shaft(
                animated_x,
                animated_z,
                animated_width,
                animated_depth,
                animated_yaw,
                intensity,
            )

        glDepthMask(GL_TRUE)

    def _draw_soft_light_shaft(
        self,
        x: float,
        z: float,
        width: float,
        depth: float,
        yaw: float,
        intensity: float,
    ) -> None:
        glPushMatrix()
        glTranslatef(x, OCEAN_SURFACE_Y - 0.22, z)
        glRotatef(yaw, 0.0, 1.0, 0.0)

        # A soft shaft is faked with several transparent planes that
        # slightly diverge in angle and width, creating a volumetric feel.
        layers = (
            (0.0, 1.00, 0.12, 0.62, 0.12, 0.010),
            (14.0, 0.82, 0.09, 0.66, 0.09, 0.008),
            (-12.0, 0.76, 0.08, 0.70, 0.08, 0.007),
            (28.0, 0.56, 0.05, 0.78, 0.06, 0.004),
            (-26.0, 0.52, 0.04, 0.80, 0.06, 0.004),
        )
        for layer_yaw, width_scale, top_alpha, bottom_scale, thickness, bottom_alpha in layers:
            self._draw_gradient_plane(
                yaw=layer_yaw,
                width=width * width_scale,
                depth=depth,
                bottom_scale=bottom_scale,
                thickness=thickness,
                top_alpha=top_alpha * intensity,
                bottom_alpha=bottom_alpha * intensity,
            )

        self._draw_shaft_core(width * 0.28, depth * 0.86, 0.035, intensity)
        glPopMatrix()

    def _draw_gradient_plane(
        self,
        yaw: float,
        width: float,
        depth: float,
        bottom_scale: float,
        thickness: float,
        top_alpha: float,
        bottom_alpha: float,
    ) -> None:
        glPushMatrix()
        glRotatef(yaw, 0.0, 1.0, 0.0)
        glBegin(GL_QUADS)
        glColor4f(0.72, 0.96, 1.00, top_alpha)
        glVertex3f(-width, 0.0, -thickness)
        glVertex3f(width, 0.0, -thickness)
        glColor4f(0.54, 0.82, 0.94, bottom_alpha)
        glVertex3f(width * bottom_scale, -depth, thickness)
        glVertex3f(-width * bottom_scale, -depth, thickness)
        glEnd()
        glPopMatrix()

    def _draw_shaft_core(self, width: float, depth: float, thickness: float, intensity: float) -> None:
        glBegin(GL_QUADS)
        glColor4f(0.84, 0.99, 1.00, 0.055 * intensity)
        glVertex3f(-width, -0.10, -thickness)
        glVertex3f(width, -0.10, -thickness)
        glColor4f(0.62, 0.88, 0.98, 0.004 * intensity)
        glVertex3f(width * 0.58, -depth, thickness)
        glVertex3f(-width * 0.58, -depth, thickness)
        glEnd()

    def _draw_water_particles(self) -> None:
        glDisable(GL_LIGHTING)
        glDepthMask(GL_FALSE)

        particles = (
            (-8.4, 1.2, -5.8, 0.035, 0.0),
            (-6.2, 2.8, -1.4, 0.026, 0.7),
            (-4.8, 4.1, 3.8, 0.030, 1.3),
            (-2.2, 1.9, -4.2, 0.022, 2.1),
            (-1.0, 3.5, 1.6, 0.034, 2.8),
            (1.8, 2.4, -2.8, 0.025, 3.4),
            (3.2, 4.5, 4.0, 0.032, 4.0),
            (5.6, 1.6, -5.2, 0.026, 4.8),
            (7.4, 3.0, -0.8, 0.038, 5.5),
            (9.0, 4.2, 2.8, 0.024, 6.1),
            (-9.5, 5.0, 0.8, 0.028, 6.8),
            (-7.0, 3.8, 5.6, 0.032, 7.5),
            (-3.5, 5.4, -6.0, 0.024, 8.2),
            (0.6, 1.4, 5.2, 0.030, 8.9),
            (4.4, 5.2, -3.6, 0.026, 9.5),
            (8.2, 2.2, 5.0, 0.034, 10.2),
        )

        glBegin(GL_QUADS)

        for base_x, base_y, base_z, size, phase_offset in particles:
            phase = self._time * 0.55 + phase_offset

            x = base_x + math.sin(phase * 0.9) * 0.18
            y = base_y + math.sin(phase * 1.2) * 0.10
            z = base_z + math.cos(phase * 0.8) * 0.16

            flicker = 0.55 + 0.45 * math.sin(phase * 1.7)
            alpha = 0.07 + 0.05 * flicker

            # Partikel dibuat sebagai bidang kecil transparan
            glColor4f(0.82, 0.98, 1.00, alpha)

            glVertex3f(x - size, y - size, z)
            glVertex3f(x + size, y - size, z)
            glVertex3f(x + size, y + size, z)
            glVertex3f(x - size, y + size, z)

            # Tambahan bidang silang kecil agar tetap terlihat dari sudut kamera lain
            glColor4f(0.72, 0.92, 0.96, alpha * 0.65)

            glVertex3f(x, y - size, z - size)
            glVertex3f(x, y - size, z + size)
            glVertex3f(x, y + size, z + size)
            glVertex3f(x, y + size, z - size)

        glEnd()

        glDepthMask(GL_TRUE)

    def _draw_bubbles(self, simulation: BubbleSimulation, camera: OrbitCamera) -> None:
        camera_x, camera_y, camera_z = camera.position

        def distance_key(bubble: object) -> float:
            delta_x = bubble.x - camera_x
            delta_y = bubble.y - camera_y
            delta_z = bubble.z - camera_z
            return delta_x * delta_x + delta_y * delta_y + delta_z * delta_z

        glEnable(GL_LIGHTING)
        glDepthMask(GL_FALSE)

        for bubble in sorted(simulation.bubbles, key=distance_key, reverse=True):
            span = max(bubble.surface_y - bubble.spawn_y, 1e-5)
            progress = max(0.0, min((bubble.y - bubble.spawn_y) / span, 1.0))
            alpha = bubble.alpha * (1.0 - 0.18 * progress)
            tint = 0.78 + 0.15 * progress

            glPushMatrix()
            glTranslatef(bubble.x, bubble.y, bubble.z)
            glRotatef(progress * 90.0, 0.0, 1.0, 0.0)
            glScalef(bubble.radius, bubble.radius, bubble.radius)
            glColor4f(0.72, 0.92, tint, alpha)
            glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.92, 0.97, 1.00, 1.0))
            glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 96.0)
            gluSphere(self._bubble_quadric, 1.0, 20, 20)
            glPopMatrix()

        glDepthMask(GL_TRUE)

    def _draw_burst_particles(self, simulation: BubbleSimulation) -> None:
        if not simulation.bursts:
            return

        glEnable(GL_LIGHTING)
        glDepthMask(GL_FALSE)

        for particle in simulation.bursts:
            alpha = particle.current_alpha

            if alpha <= 0.01:
                continue

            glPushMatrix()
            glTranslatef(particle.x, particle.y, particle.z)
            glScalef(particle.radius, particle.radius, particle.radius)
            glColor4f(0.82, 0.96, 1.0, alpha)
            glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.95, 0.98, 1.0, 1.0))
            glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 84.0)
            gluSphere(self._bubble_quadric, 1.0, 10, 10)
            glPopMatrix()

        glDepthMask(GL_TRUE)