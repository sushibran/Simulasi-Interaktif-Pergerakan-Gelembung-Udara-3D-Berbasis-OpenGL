from __future__ import annotations

from dataclasses import dataclass

import pygame
from OpenGL.GL import (
    GL_BLEND,
    GL_DEPTH_TEST,
    GL_FOG,
    GL_LIGHTING,
    GL_MODELVIEW,
    GL_ONE_MINUS_SRC_ALPHA,
    GL_PROJECTION,
    GL_QUADS,
    GL_RGBA,
    GL_SRC_ALPHA,
    GL_UNSIGNED_BYTE,
    glBegin,
    glBlendFunc,
    glColor4f,
    glDisable,
    glDrawPixels,
    glEnable,
    glEnd,
    glLoadIdentity,
    glMatrixMode,
    glOrtho,
    glPopMatrix,
    glPushMatrix,
    glRasterPos2f,
    glVertex2f,
)

from .config import MAX_BUBBLE_COUNT, MIN_BUBBLE_COUNT
from .simulation import BubbleSimulation


def _clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(value, maximum))


@dataclass(frozen=True)
class ParameterSpec:
    key: str
    label: str
    minimum: float
    maximum: float
    step: float
    decimals: int


PARAMETER_SPECS: tuple[ParameterSpec, ...] = (
    ParameterSpec("bubble_count", "Jumlah Bubble", MIN_BUBBLE_COUNT, MAX_BUBBLE_COUNT, 6.0, 0),
    ParameterSpec("speed_multiplier", "Kecepatan Naik", 0.4, 2.4, 0.1, 2),
    ParameterSpec("wobble_multiplier", "Intensitas Zig-zag", 0.3, 2.2, 0.1, 2),
    ParameterSpec("growth_multiplier", "Pembesaran Bubble", 0.3, 2.2, 0.1, 2),
)


class OverlayHUD:
    def __init__(self) -> None:
        pygame.font.init()
        self.visible = True
        self.selected_index = 0
        self._title_font = pygame.font.Font(None, 28)
        self._body_font = pygame.font.Font(None, 22)
        self._small_font = pygame.font.Font(None, 18)

    @property
    def selected_spec(self) -> ParameterSpec:
        return PARAMETER_SPECS[self.selected_index]

    def cycle_parameter(self, direction: int) -> None:
        self.selected_index = (self.selected_index + direction) % len(PARAMETER_SPECS)

    def select_parameter(self, index: int) -> None:
        self.selected_index = max(0, min(index, len(PARAMETER_SPECS) - 1))

    def toggle_visible(self) -> None:
        self.visible = not self.visible

    def render(
        self,
        width: int,
        height: int,
        simulation: BubbleSimulation,
        fps: float,
        fog_enabled: bool,
    ) -> None:
        if not self.visible:
            return

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, width, height, 0, -1, 1)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_FOG)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        self._draw_rect(18, 18, 400, 274, (0.03, 0.09, 0.14, 0.78))
        self._draw_rect(18, 18, 400, 38, (0.05, 0.18, 0.24, 0.92))
        self._draw_rect(18, 302, 400, 118, (0.03, 0.08, 0.12, 0.70))

        self._draw_text("Panel Parameter Laut Terbuka", 34, 28, (226, 248, 255), self._title_font)
        self._draw_text(
            f"FPS {fps:5.1f}   |   Fog {'ON' if fog_enabled else 'OFF'}   |   "
            f"Status {'Pause' if simulation.paused else 'Berjalan'}",
            34,
            66,
            (170, 224, 240),
            self._small_font,
        )

        line_y = 102
        for index, spec in enumerate(PARAMETER_SPECS):
            selected = index == self.selected_index
            value = self._parameter_value(simulation, spec)
            ratio = (value - spec.minimum) / max(spec.maximum - spec.minimum, 1e-5)
            ratio = _clamp(ratio, 0.0, 1.0)

            if selected:
                self._draw_rect(28, line_y - 8, 380, 42, (0.10, 0.28, 0.35, 0.74))
            else:
                self._draw_rect(28, line_y - 8, 380, 42, (0.07, 0.15, 0.21, 0.34))

            self._draw_text(spec.label, 40, line_y, (228, 244, 248), self._body_font)
            self._draw_text(
                self._format_value(spec, value),
                285,
                line_y,
                (130, 220, 240) if selected else (188, 222, 232),
                self._body_font,
            )
            self._draw_bar(40, line_y + 22, 300, 8, ratio, selected)
            line_y += 48

        self._draw_text("Kontrol HUD", 34, 314, (226, 248, 255), self._body_font)
        self._draw_text("Tab / Shift+Tab : pindah parameter", 40, 344, (188, 222, 232), self._small_font)
        self._draw_text("Z / X : kurangi / tambah nilai", 40, 364, (188, 222, 232), self._small_font)
        self._draw_text("1 - 4 : pilih parameter cepat    H : sembunyi/tampil panel", 40, 384, (188, 222, 232), self._small_font)

        glEnable(GL_DEPTH_TEST)
        if fog_enabled:
            glEnable(GL_FOG)

        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def _parameter_value(self, simulation: BubbleSimulation, spec: ParameterSpec) -> float:
        if spec.key == "bubble_count":
            return float(simulation.bubble_count)
        return float(getattr(simulation.parameters, spec.key))

    def _format_value(self, spec: ParameterSpec, value: float) -> str:
        if spec.decimals == 0:
            return f"{int(round(value))}"
        return f"x{value:.{spec.decimals}f}"

    def _draw_bar(self, x: float, y: float, width: float, height: float, ratio: float, selected: bool) -> None:
        self._draw_rect(x, y, width, height, (0.14, 0.23, 0.29, 0.88))
        fill_width = max(6.0, width * ratio)
        color = (0.32, 0.84, 0.94, 0.95) if selected else (0.24, 0.63, 0.76, 0.78)
        self._draw_rect(x, y, fill_width, height, color)

    def _draw_rect(self, x: float, y: float, width: float, height: float, color: tuple[float, float, float, float]) -> None:
        glColor4f(*color)
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()

    def _draw_text(
        self,
        text: str,
        x: float,
        y: float,
        color: tuple[int, int, int],
        font: pygame.font.Font,
    ) -> None:
        surface = font.render(text, True, color)
        pixel_data = pygame.image.tostring(surface, "RGBA", True)

        glColor4f(1.0, 1.0, 1.0, 1.0)
        glRasterPos2f(x, y + surface.get_height())
        glDrawPixels(surface.get_width(), surface.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, pixel_data)
