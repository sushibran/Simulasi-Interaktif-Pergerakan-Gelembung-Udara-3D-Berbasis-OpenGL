from __future__ import annotations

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
    GL_LINE_LOOP,
    GL_LINES,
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
from .config import CLEAR_COLOR, FOG_COLOR, ROOM_HALF_DEPTH, ROOM_HALF_HEIGHT, ROOM_HALF_WIDTH
from .simulation import BubbleSimulation


class SceneRenderer:
    def __init__(self) -> None:
        self.fog_enabled = True
        self._bubble_quadric = gluNewQuadric()
        gluQuadricNormals(self._bubble_quadric, GLU_SMOOTH)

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

    def render(self, simulation: BubbleSimulation, camera: OrbitCamera) -> None:
        glEnable(GL_DEPTH_TEST)
        self.set_fog_enabled(self.fog_enabled)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        camera.apply()

        self._draw_water_volume()
        self._draw_floor_grid()
        self._draw_surface()
        self._draw_bubbles(simulation, camera)

    def _configure_lighting(self) -> None:
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glLightfv(GL_LIGHT0, GL_POSITION, (2.0, 8.5, 5.0, 1.0))
        glLightfv(GL_LIGHT0, GL_AMBIENT, (0.20, 0.28, 0.32, 1.0))
        glLightfv(GL_LIGHT0, GL_SPECULAR, (0.90, 0.95, 1.00, 1.0))
        glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.75, 0.90, 1.00, 1.0))

        glEnable(GL_LIGHT1)
        glLightfv(GL_LIGHT1, GL_POSITION, (-4.0, 4.0, -2.0, 1.0))
        glLightfv(GL_LIGHT1, GL_AMBIENT, (0.05, 0.08, 0.10, 1.0))
        glLightfv(GL_LIGHT1, GL_SPECULAR, (0.35, 0.45, 0.55, 1.0))
        glLightfv(GL_LIGHT1, GL_DIFFUSE, (0.18, 0.26, 0.35, 1.0))

        glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (0.12, 0.18, 0.22, 1.0))

    def _configure_fog(self) -> None:
        glFogi(GL_FOG_MODE, GL_EXP2)
        glFogfv(GL_FOG_COLOR, FOG_COLOR)
        glFogf(GL_FOG_DENSITY, 0.045)
        glHint(GL_FOG_HINT, GL_NICEST)
        self.set_fog_enabled(self.fog_enabled)

    def _draw_water_volume(self) -> None:
        width = ROOM_HALF_WIDTH
        height = ROOM_HALF_HEIGHT
        depth = ROOM_HALF_DEPTH

        glDisable(GL_LIGHTING)
        glDepthMask(GL_FALSE)
        glBegin(GL_QUADS)

        glColor4f(0.03, 0.16, 0.28, 0.26)
        glVertex3f(-width, -height, -depth)
        glVertex3f(width, -height, -depth)
        glColor4f(0.08, 0.30, 0.45, 0.13)
        glVertex3f(width, height, -depth)
        glVertex3f(-width, height, -depth)

        glColor4f(0.02, 0.13, 0.24, 0.16)
        glVertex3f(-width, -height, depth)
        glVertex3f(-width, -height, -depth)
        glColor4f(0.07, 0.28, 0.40, 0.08)
        glVertex3f(-width, height, -depth)
        glVertex3f(-width, height, depth)

        glColor4f(0.02, 0.13, 0.24, 0.16)
        glVertex3f(width, -height, -depth)
        glVertex3f(width, -height, depth)
        glColor4f(0.07, 0.28, 0.40, 0.08)
        glVertex3f(width, height, depth)
        glVertex3f(width, height, -depth)

        glColor4f(0.01, 0.09, 0.18, 0.42)
        glVertex3f(-width, -height, depth)
        glVertex3f(width, -height, depth)
        glColor4f(0.02, 0.16, 0.26, 0.32)
        glVertex3f(width, -height, -depth)
        glVertex3f(-width, -height, -depth)

        glEnd()
        glDepthMask(GL_TRUE)

        glLineWidth(1.6)
        glBegin(GL_LINES)
        glColor4f(0.50, 0.85, 1.00, 0.28)

        edges = [
            (-width, -height, -depth, width, -height, -depth),
            (width, -height, -depth, width, height, -depth),
            (width, height, -depth, -width, height, -depth),
            (-width, height, -depth, -width, -height, -depth),
            (-width, -height, depth, width, -height, depth),
            (width, -height, depth, width, height, depth),
            (width, height, depth, -width, height, depth),
            (-width, height, depth, -width, -height, depth),
            (-width, -height, -depth, -width, -height, depth),
            (width, -height, -depth, width, -height, depth),
            (width, height, -depth, width, height, depth),
            (-width, height, -depth, -width, height, depth),
        ]
        for x1, y1, z1, x2, y2, z2 in edges:
            glVertex3f(x1, y1, z1)
            glVertex3f(x2, y2, z2)
        glEnd()

    def _draw_floor_grid(self) -> None:
        width = ROOM_HALF_WIDTH
        height = ROOM_HALF_HEIGHT
        depth = ROOM_HALF_DEPTH
        step = 0.6

        glDisable(GL_LIGHTING)
        glLineWidth(1.0)
        glBegin(GL_LINES)
        glColor4f(0.35, 0.68, 0.82, 0.18)

        cursor = -width
        while cursor <= width + 1e-5:
            glVertex3f(cursor, -height + 0.001, -depth)
            glVertex3f(cursor, -height + 0.001, depth)
            cursor += step

        cursor = -depth
        while cursor <= depth + 1e-5:
            glVertex3f(-width, -height + 0.001, cursor)
            glVertex3f(width, -height + 0.001, cursor)
            cursor += step

        glEnd()

    def _draw_surface(self) -> None:
        width = ROOM_HALF_WIDTH
        depth = ROOM_HALF_DEPTH
        surface_y = ROOM_HALF_HEIGHT - 0.02

        glDisable(GL_LIGHTING)
        glDepthMask(GL_FALSE)

        glBegin(GL_QUADS)
        glColor4f(0.40, 0.88, 0.96, 0.12)
        glVertex3f(-width, surface_y, -depth)
        glVertex3f(width, surface_y, -depth)
        glColor4f(0.65, 0.98, 1.00, 0.08)
        glVertex3f(width, surface_y, depth)
        glVertex3f(-width, surface_y, depth)
        glEnd()

        glBegin(GL_LINE_LOOP)
        glColor4f(0.72, 0.95, 1.00, 0.28)
        glVertex3f(-width, surface_y, -depth)
        glVertex3f(width, surface_y, -depth)
        glVertex3f(width, surface_y, depth)
        glVertex3f(-width, surface_y, depth)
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
