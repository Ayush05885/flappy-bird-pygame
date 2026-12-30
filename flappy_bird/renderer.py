"""Pygame rendering routines for Flappy Bird."""

from __future__ import annotations

import math

import pygame

from flappy_bird.config import DEFAULT_PALETTE, ColorRGB, GameConfig, Palette
from flappy_bird.physics import Bird, GamePhase, GameState, PipePair


def _lerp_color(start: ColorRGB, end: ColorRGB, t: float) -> ColorRGB:
    return (
        int(start[0] + (end[0] - start[0]) * t),
        int(start[1] + (end[1] - start[1]) * t),
        int(start[2] + (end[2] - start[2]) * t),
    )


class GameRenderer:
    """Stateless-style renderer backed by pre-rendered gradient and font caches."""

    def __init__(self, config: GameConfig, palette: Palette = DEFAULT_PALETTE) -> None:
        self.config = config
        self.palette = palette
        self._sky = self._build_sky_surface()
        self._font_title = pygame.font.SysFont("segoeui,arial,sans", 44, bold=True)
        self._font_score = pygame.font.SysFont("segoeui,arial,sans", 52, bold=True)
        self._font_heading = pygame.font.SysFont("segoeui,arial,sans", 25, bold=True)
        self._font_body = pygame.font.SysFont("segoeui,arial,sans", 16, bold=False)
        self._font_small = pygame.font.SysFont("segoeui,arial,sans", 14, bold=True)

    def _build_sky_surface(self) -> pygame.Surface:
        surface = pygame.Surface((self.config.width, int(self.config.play_height)))
        height = surface.get_height()
        mid = int(height * 0.56)
        for y in range(height):
            if y < mid:
                color = _lerp_color(self.palette.sky_top, self.palette.sky_mid, y / max(1, mid))
            else:
                ratio = (y - mid) / max(1, height - mid)
                color = _lerp_color(self.palette.sky_mid, self.palette.sky_bottom, ratio)
            pygame.draw.line(surface, color, (0, y), (self.config.width, y))

        # Soft glowing sun in upper right sky (below title band for crisp text legibility)
        sun_center = (int(self.config.width * 0.80), int(height * 0.34))
        for radius, alpha in ((62, 28), (44, 48)):
            glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*self.palette.sun_glow, alpha), (radius, radius), radius)
            surface.blit(glow, (sun_center[0] - radius, sun_center[1] - radius))
        pygame.draw.circle(surface, self.palette.sun, sun_center, 28)
        return surface

    def draw(self, surface: pygame.Surface, state: GameState, muted: bool = False) -> None:
        """Render the complete frame onto surface."""
        surface.blit(self._sky, (0, 0))
        self._draw_clouds(surface, state.cloud_scroll)
        self._draw_hills(surface, state.hill_scroll)

        for pipe in state.pipes:
            self._draw_pipe(surface, pipe)

        self._draw_ground(surface, state.ground_scroll)
        self._draw_bird(surface, state.bird)

        if state.phase == GamePhase.TITLE:
            self._draw_title_overlay(surface, state.high_score)
        elif state.phase == GamePhase.PLAYING:
            self._draw_hud(surface, state.score, state.high_score, muted)
        elif state.phase == GamePhase.PAUSED:
            self._draw_pause_overlay(surface)
        elif state.phase == GamePhase.GAME_OVER:
            self._draw_gameover_overlay(surface, state.score, state.high_score)

    def _draw_clouds(self, surface: pygame.Surface, scroll: float) -> None:
        anchors = ((62, 198, 1.0), (225, 162, 0.88), (372, 232, 1.05))
        for base_x, y, scale in anchors:
            for offset in (0, self.config.width):
                x = int(base_x - scroll + offset)
                if -120 <= x <= self.config.width + 120:
                    r = int(20 * scale)
                    pygame.draw.ellipse(
                        surface,
                        self.palette.cloud_shadow,
                        pygame.Rect(x - r, y - r // 3 + 5, r * 3, r),
                    )
                    pygame.draw.circle(surface, self.palette.cloud, (x, y), int(r * 0.8))
                    pygame.draw.circle(surface, self.palette.cloud, (x + int(r * 0.8), y - int(r * 0.35)), r)
                    pygame.draw.circle(surface, self.palette.cloud, (x + int(r * 1.6), y), int(r * 0.72))

    def _draw_hills(self, surface: pygame.Surface, scroll: float) -> None:
        base_y = int(self.config.play_height)
        for offset in (0, self.config.width):
            far_points = [
                (-20 + offset - int(scroll * 0.5), base_y),
                (70 + offset - int(scroll * 0.5), base_y - 68),
                (170 + offset - int(scroll * 0.5), base_y - 42),
                (280 + offset - int(scroll * 0.5), base_y - 84),
                (390 + offset - int(scroll * 0.5), base_y - 46),
                (self.config.width + 20 + offset - int(scroll * 0.5), base_y),
            ]
            pygame.draw.polygon(surface, self.palette.hill_far, far_points)

        for offset in (0, self.config.width):
            near_points = [
                (-20 + offset - int(scroll), base_y),
                (55 + offset - int(scroll), base_y - 38),
                (150 + offset - int(scroll), base_y - 18),
                (260 + offset - int(scroll), base_y - 50),
                (365 + offset - int(scroll), base_y - 26),
                (self.config.width + 20 + offset - int(scroll), base_y),
            ]
            pygame.draw.polygon(surface, self.palette.hill_near, near_points)

    def _draw_pipe(self, surface: pygame.Surface, pipe: PipePair) -> None:
        play_h = int(self.config.play_height)
        px = int(pipe.x)
        pw = int(pipe.width)
        overhang = self.config.pipe_cap_overhang
        cap_h = self.config.pipe_cap_height

        # Upper pipe body + cap
        top_h = int(max(0.0, pipe.gap_top))
        if top_h > 0:
            body_rect = pygame.Rect(px, 0, pw, max(0, top_h - cap_h + 2))
            self._draw_shaded_bar(surface, body_rect)
            cap_rect = pygame.Rect(px - overhang, max(0, top_h - cap_h), pw + overhang * 2, cap_h)
            self._draw_shaded_bar(surface, cap_rect)

        # Lower pipe body + cap
        bottom_y = int(pipe.gap_bottom)
        bottom_h = max(0, play_h - bottom_y)
        if bottom_h > 0:
            body_rect = pygame.Rect(px, bottom_y + cap_h - 2, pw, max(0, bottom_h - cap_h + 2))
            self._draw_shaded_bar(surface, body_rect)
            cap_rect = pygame.Rect(px - overhang, bottom_y, pw + overhang * 2, cap_h)
            self._draw_shaded_bar(surface, cap_rect)

    def _draw_shaded_bar(self, surface: pygame.Surface, rect: pygame.Rect) -> None:
        if rect.height <= 0 or rect.width <= 0:
            return
        pygame.draw.rect(surface, self.palette.pipe_mid, rect, border_radius=4)
        highlight_w = max(6, int(rect.width * 0.22))
        shadow_w = max(8, int(rect.width * 0.24))
        pygame.draw.rect(
            surface,
            self.palette.pipe_light,
            pygame.Rect(rect.x + 6, rect.y + 2, highlight_w, max(0, rect.height - 4)),
        )
        pygame.draw.rect(
            surface,
            self.palette.pipe_dark,
            pygame.Rect(rect.right - shadow_w - 2, rect.y + 2, shadow_w, max(0, rect.height - 4)),
        )
        pygame.draw.rect(surface, self.palette.pipe_outline, rect, width=2, border_radius=4)

    def _draw_ground(self, surface: pygame.Surface, scroll: float) -> None:
        y = int(self.config.play_height)
        pygame.draw.rect(
            surface,
            self.palette.ground_body,
            pygame.Rect(0, y, self.config.width, self.config.ground_height),
        )
        pygame.draw.rect(surface, self.palette.ground_top, pygame.Rect(0, y, self.config.width, 16))
        pygame.draw.rect(surface, self.palette.ground_edge, pygame.Rect(0, y + 16, self.config.width, 4))

        stripe_spacing = 48
        offset = int(scroll) % stripe_spacing
        for x in range(-stripe_spacing, self.config.width + stripe_spacing, stripe_spacing):
            sx = x - offset
            points = [
                (sx, y + 20),
                (sx + 20, y + 20),
                (sx + 6, y + self.config.ground_height),
                (sx - 14, y + self.config.ground_height),
            ]
            pygame.draw.polygon(surface, self.palette.ground_stripe, points)
        pygame.draw.line(surface, self.palette.pipe_outline, (0, y), (self.config.width, y), 2)

    def _draw_bird(self, surface: pygame.Surface, bird: Bird) -> None:
        sprite = pygame.Surface((68, 52), pygame.SRCALPHA)
        cx, cy = 32, 26

        # Tail feathers
        tail = [(cx - 18, cy - 2), (cx - 26, cy - 7), (cx - 24, cy + 5)]
        pygame.draw.polygon(sprite, self.palette.bird_wing, tail)
        pygame.draw.polygon(sprite, self.palette.bird_outline, tail, 2)

        # Body & belly highlight
        body_rect = pygame.Rect(cx - 18, cy - 14, 36, 28)
        pygame.draw.ellipse(sprite, self.palette.bird_body, body_rect)
        pygame.draw.ellipse(sprite, self.palette.bird_belly, pygame.Rect(cx - 12, cy + 1, 24, 11))
        pygame.draw.ellipse(sprite, self.palette.bird_outline, body_rect, 2)

        # Animated wing
        wing_offset = math.sin(bird.wing_phase) * 5.0
        wing_rect = pygame.Rect(cx - 13, int(cy - 3 + wing_offset), 18, 12)
        pygame.draw.ellipse(sprite, self.palette.bird_wing, wing_rect)
        pygame.draw.ellipse(sprite, self.palette.bird_outline, wing_rect, 2)

        # Eye
        pygame.draw.circle(sprite, self.palette.eye_white, (cx + 8, cy - 5), 6)
        pygame.draw.circle(sprite, self.palette.bird_outline, (cx + 8, cy - 5), 6, 2)
        pygame.draw.circle(sprite, self.palette.eye_pupil, (cx + 10, cy - 5), 2)

        # Beak
        beak = [(cx + 15, cy - 2), (cx + 28, cy + 2), (cx + 15, cy + 7)]
        pygame.draw.polygon(sprite, self.palette.bird_beak, beak)
        pygame.draw.polygon(sprite, self.palette.bird_outline, beak, 2)

        rotated = pygame.transform.rotozoom(sprite, bird.tilt_deg, 1.0)
        rect = rotated.get_rect(center=(int(bird.x), int(bird.y)))
        surface.blit(rotated, rect)

    def _draw_shadow_text(
        self,
        surface: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: ColorRGB,
        center: tuple[int, int],
        shadow_offset: int = 3,
    ) -> None:
        shadow = font.render(text, True, self.palette.panel_bg)
        label = font.render(text, True, color)
        surface.blit(shadow, shadow.get_rect(center=(center[0] + shadow_offset, center[1] + shadow_offset)))
        surface.blit(label, label.get_rect(center=center))

    def _draw_hud(self, surface: pygame.Surface, score: int, high_score: int, muted: bool) -> None:
        self._draw_shadow_text(surface, str(score), self._font_score, self.palette.white, (self.config.width // 2, 64))
        best_label = self._font_small.render(f"BEST {high_score}", True, self.palette.gold)
        surface.blit(best_label, (16, 16))
        mute_text = "MUTED [M]" if muted else "SOUND [M]"
        mute_label = self._font_small.render(mute_text, True, self.palette.text_muted)
        surface.blit(mute_label, (self.config.width - mute_label.get_width() - 16, 16))

    def _draw_panel(self, surface: pygame.Surface, rect: pygame.Rect) -> None:
        panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(panel, (*self.palette.panel_bg, 244), panel.get_rect(), border_radius=16)
        pygame.draw.rect(panel, self.palette.panel_border, panel.get_rect(), width=2, border_radius=16)
        surface.blit(panel, rect.topleft)

    def _draw_title_overlay(self, surface: pygame.Surface, high_score: int) -> None:
        cx = self.config.width // 2
        self._draw_shadow_text(surface, "Flappy Bird", self._font_title, self.palette.white, (cx, 108))
        badge_rect = pygame.Rect(cx - 102, 142, 204, 28)
        pygame.draw.rect(surface, self.palette.panel_bg, badge_rect, border_radius=14)
        pygame.draw.rect(surface, self.palette.accent, badge_rect, width=1, border_radius=14)
        sub = self._font_small.render("PYTHON  •  PYGAME", True, self.palette.accent)
        surface.blit(sub, sub.get_rect(center=badge_rect.center))

        card = pygame.Rect(cx - 178, 360, 356, 134)
        self._draw_panel(surface, card)
        self._draw_shadow_text(surface, "Press SPACE or Click", self._font_heading, self.palette.white, (cx, 398), 1)
        hint = self._font_body.render("P: Pause   •   M: Mute   •   Esc: Quit", True, self.palette.text_muted)
        surface.blit(hint, hint.get_rect(center=(cx, 434)))
        best = self._font_small.render(f"HIGH SCORE: {high_score}", True, self.palette.gold)
        surface.blit(best, best.get_rect(center=(cx, 468)))

    def _draw_pause_overlay(self, surface: pygame.Surface) -> None:
        cx = self.config.width // 2
        card = pygame.Rect(cx - 166, 238, 332, 130)
        self._draw_panel(surface, card)
        self._draw_shadow_text(surface, "Paused", self._font_heading, self.palette.white, (cx, 280), 2)
        hint = self._font_body.render("Press P to resume  •  R to restart", True, self.palette.text_muted)
        surface.blit(hint, hint.get_rect(center=(cx, 326)))

    def _draw_gameover_overlay(self, surface: pygame.Surface, score: int, high_score: int) -> None:
        cx = self.config.width // 2
        card = pygame.Rect(cx - 166, 154, 332, 214)
        self._draw_panel(surface, card)
        self._draw_shadow_text(surface, "Game Over", self._font_heading, self.palette.accent, (cx, 194), 2)

        score_label = self._font_small.render("SCORE", True, self.palette.text_muted)
        best_label = self._font_small.render("BEST", True, self.palette.text_muted)
        surface.blit(score_label, score_label.get_rect(center=(cx - 64, 236)))
        surface.blit(best_label, best_label.get_rect(center=(cx + 64, 236)))

        self._draw_shadow_text(surface, str(score), self._font_score, self.palette.white, (cx - 64, 274), 2)
        self._draw_shadow_text(surface, str(high_score), self._font_score, self.palette.gold, (cx + 64, 274), 2)

        hint = self._font_body.render("Press R or SPACE to play again", True, self.palette.text_muted)
        surface.blit(hint, hint.get_rect(center=(cx, 336)))
