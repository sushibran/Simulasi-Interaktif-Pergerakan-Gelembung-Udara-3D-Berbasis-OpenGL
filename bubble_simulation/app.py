from __future__ import annotations

import pygame
from pygame.locals import DOUBLEBUF, OPENGL, RESIZABLE

from .camera import OrbitCamera
from .config import (
    CAMERA_DISTANCE,
    CAMERA_PITCH,
    CAMERA_TARGET,
    CAMERA_YAW,
    DEFAULT_BUBBLE_COUNT,
    TARGET_FPS,
    WINDOW_HEIGHT,
    WINDOW_TITLE,
    WINDOW_WIDTH,
)
from .overlay import OverlayHUD, PARAMETER_SPECS
from .renderer import SceneRenderer
from .simulation import BubbleSimulation

INCREASE_KEYS = tuple(
    key
    for key in (
        pygame.K_EQUALS,
        getattr(pygame, "K_PLUS", None),
        pygame.K_RIGHTBRACKET,
        pygame.K_PERIOD,
    )
    if key is not None
)
DECREASE_KEYS = tuple(
    key
    for key in (
        pygame.K_MINUS,
        getattr(pygame, "K_UNDERSCORE", None),
        pygame.K_LEFTBRACKET,
        pygame.K_COMMA,
    )
    if key is not None
)


class BubbleSimulationApp:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(WINDOW_TITLE)
        pygame.display.gl_set_attribute(pygame.GL_DOUBLEBUFFER, 1)
        pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)

        self._window_size = (WINDOW_WIDTH, WINDOW_HEIGHT)
        self._flags = DOUBLEBUF | OPENGL | RESIZABLE
        pygame.display.set_mode(self._window_size, self._flags)

        self.clock = pygame.time.Clock()
        self.camera = OrbitCamera(
            distance=CAMERA_DISTANCE,
            yaw=CAMERA_YAW,
            pitch=CAMERA_PITCH,
            target=list(CAMERA_TARGET),
        )
        self.simulation = BubbleSimulation(DEFAULT_BUBBLE_COUNT)
        self.renderer = SceneRenderer()
        self.overlay = OverlayHUD()
        self.renderer.initialize(*self._window_size)

        self.dragging = False
        self.running = True
        self._caption_timer = 0.0
        self._update_caption(force=True)

    def run(self) -> int:
        try:
            while self.running:
                delta_time = min(self.clock.tick(TARGET_FPS) / 1000.0, 0.05)
                self._handle_events()
                self._handle_pressed_keys(delta_time)
                self.simulation.update(delta_time)
                self.renderer.render(self.simulation, self.camera, delta_time)
                self.overlay.render(
                    self._window_size[0],
                    self._window_size[1],
                    self.simulation,
                    self.clock.get_fps(),
                    self.renderer.fog_enabled,
                )
                pygame.display.flip()
                self._update_caption(delta_time)
        finally:
            pygame.quit()
        return 0

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                self._resize_window(event.w, event.h)
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.dragging = True
                elif event.button == 4:
                    self.camera.zoom(-0.55)
                elif event.button == 5:
                    self.camera.zoom(0.55)
            elif event.type == pygame.MOUSEWHEEL:
                self.camera.zoom(-event.y * 0.45)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging = False
            elif event.type == pygame.MOUSEMOTION and self.dragging:
                delta_x, delta_y = event.rel
                self.camera.rotate(delta_x * 0.35, -delta_y * 0.28)

    def _handle_keydown(self, event: pygame.event.Event) -> None:
        key = event.key

        if key == pygame.K_ESCAPE:
            self.running = False
        elif key == pygame.K_SPACE:
            self.simulation.toggle_pause()
        elif key == pygame.K_r:
            self.simulation.reset()
        elif key == pygame.K_f:
            self.renderer.set_fog_enabled(not self.renderer.fog_enabled)
        elif key == pygame.K_h:
            self.overlay.toggle_visible()
        elif key == pygame.K_TAB:
            direction = -1 if event.mod & pygame.KMOD_SHIFT else 1
            self.overlay.cycle_parameter(direction)
        elif key == pygame.K_z:
            self._adjust_selected_parameter(-1)
        elif key == pygame.K_x:
            self._adjust_selected_parameter(1)
        elif pygame.K_1 <= key < pygame.K_1 + len(PARAMETER_SPECS):
            self.overlay.select_parameter(key - pygame.K_1)
        elif key in INCREASE_KEYS:
            self.simulation.set_bubble_count(self.simulation.bubble_count + 6)
        elif key in DECREASE_KEYS:
            self.simulation.set_bubble_count(self.simulation.bubble_count - 6)
        self._update_caption(force=True)

    def _handle_pressed_keys(self, delta_time: float) -> None:
        keys = pygame.key.get_pressed()
        rotate_speed = 55.0 * delta_time
        zoom_speed = 3.5 * delta_time

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.camera.rotate(-rotate_speed, 0.0)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.camera.rotate(rotate_speed, 0.0)
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.camera.rotate(0.0, rotate_speed * 0.55)
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.camera.rotate(0.0, -rotate_speed * 0.55)
        if keys[pygame.K_q]:
            self.camera.zoom(-zoom_speed)
        if keys[pygame.K_e]:
            self.camera.zoom(zoom_speed)

    def _resize_window(self, width: int, height: int) -> None:
        self._window_size = (max(800, width), max(600, height))
        pygame.display.set_mode(self._window_size, self._flags)
        fog_enabled = self.renderer.fog_enabled
        self.renderer = SceneRenderer()
        self.renderer.fog_enabled = fog_enabled
        self.renderer.initialize(*self._window_size)
        self._update_caption(force=True)

    def _adjust_selected_parameter(self, direction: int) -> None:
        spec = self.overlay.selected_spec
        if spec.key == "bubble_count":
            new_count = int(self.simulation.bubble_count + (spec.step * direction))
            self.simulation.set_bubble_count(new_count)
            return

        self.simulation.adjust_parameter(spec.key, spec.step * direction)

    def _update_caption(self, delta_time: float = 0.0, force: bool = False) -> None:
        self._caption_timer += delta_time
        if not force and self._caption_timer < 0.25:
            return

        self._caption_timer = 0.0
        status = "Pause" if self.simulation.paused else "Berjalan"
        fog = "ON" if self.renderer.fog_enabled else "OFF"
        caption = (
            f"{WINDOW_TITLE} | Bubble: {self.simulation.bubble_count} | "
            f"Status: {status} | Fog: {fog} | "
            "Mouse drag: orbit | Scroll/Q-E: zoom | Z/X: tune parameter | "
            "Tab: pilih parameter | H: HUD | Space: pause | Esc: keluar"
        )
        pygame.display.set_caption(caption)
