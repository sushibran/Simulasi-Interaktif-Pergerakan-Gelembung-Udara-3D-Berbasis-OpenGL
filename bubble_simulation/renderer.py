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
        self._draw_vent_fields(simulation)
        self._draw_kelp_fields(simulation)
        self._draw_surface_glow()
        self._draw_light_shafts()
        self._draw_bubbles(simulation, camera)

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

    def _draw_surface_glow(self) -> None:
        radius = OCEAN_SCENE_RADIUS
        surface_y = OCEAN_SURFACE_Y - 0.05

        glDisable(GL_LIGHTING)
        glDepthMask(GL_FALSE)

        glBegin(GL_QUADS)
        glColor4f(0.62, 0.96, 1.00, 0.10)
        glVertex3f(-radius, surface_y, -radius)
        glVertex3f(radius, surface_y, -radius)
        glColor4f(0.28, 0.62, 0.72, 0.02)
        glVertex3f(radius, surface_y, radius)
        glVertex3f(-radius, surface_y, radius)

        glColor4f(0.18, 0.42, 0.54, 0.06)
        glVertex3f(-radius * 0.82, surface_y - 0.90, -radius * 0.82)
        glVertex3f(radius * 0.82, surface_y - 0.90, -radius * 0.82)
        glColor4f(0.10, 0.22, 0.32, 0.01)
        glVertex3f(radius * 0.82, surface_y - 0.90, radius * 0.82)
        glVertex3f(-radius * 0.82, surface_y - 0.90, radius * 0.82)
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
