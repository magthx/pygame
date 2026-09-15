import math

import pygame

from settings import COLOR_POWERUP_BOMB, COLOR_POWERUP_FIRE, COLOR_POWERUP_SPEED, TILE_SIZE

BOMB = "bomb"
FIRE = "fire"
SPEED = "speed"

GLOW_COLORS = {
    BOMB: (150, 155, 165),
    FIRE: (255, 150, 60),
    SPEED: (255, 235, 110),
}

FIRE_ICON_POINTS = [(0, -12), (6, -2), (4, 9), (0, 12), (-4, 9), (-6, -2)]
BOLT_ICON_POINTS = [(-2, -12), (5, -12), (-1, -1), (4, -1), (-4, 12), (0, 1), (-5, 1)]


class PowerUp:
    def __init__(self, col, row, kind):
        self.col = col
        self.row = row
        self.kind = kind
        self.age_seconds = 0.0

    def update(self, elapsed_seconds):
        self.age_seconds += elapsed_seconds

    def draw(self, surface, y_offset):
        center_x = self.col * TILE_SIZE + TILE_SIZE // 2
        resting_center_y = y_offset + self.row * TILE_SIZE + TILE_SIZE // 2
        float_bob = math.sin(self.age_seconds * 3.2) * 3
        center_y = resting_center_y + float_bob

        shadow_rect = pygame.Rect(0, 0, TILE_SIZE * 0.46, TILE_SIZE * 0.16)
        shadow_rect.center = (center_x, resting_center_y + TILE_SIZE * 0.3)
        pygame.draw.ellipse(surface, (25, 70, 35), shadow_rect)

        self._draw_glow(surface, center_x, center_y)

        if self.kind == BOMB:
            self._draw_bomb_icon(surface, center_x, center_y)
        elif self.kind == FIRE:
            self._draw_fire_icon(surface, center_x, center_y)
        elif self.kind == SPEED:
            self._draw_speed_icon(surface, center_x, center_y)

    def _draw_glow(self, surface, center_x, center_y):
        glow_color = GLOW_COLORS[self.kind]
        pulse = 0.5 + 0.5 * math.sin(self.age_seconds * 3.0)
        base_radius = TILE_SIZE * 0.34
        layer_count = 4
        for layer in range(layer_count):
            fraction = layer / (layer_count - 1)
            layer_radius = base_radius * (1 - fraction * 0.55) * (0.94 + 0.06 * pulse)
            layer_color = _blend_colors((22, 60, 30), glow_color, 0.3 + 0.7 * fraction)
            pygame.draw.circle(surface, layer_color, (center_x, center_y), int(layer_radius))

    @staticmethod
    def _draw_bomb_icon(surface, center_x, center_y):
        layer_count = 4
        base_radius = 9
        for layer in range(layer_count):
            fraction = layer / (layer_count - 1)
            layer_radius = base_radius * (1 - fraction * 0.6)
            layer_color = _blend_colors(COLOR_POWERUP_BOMB, (150, 155, 165), fraction * 0.85)
            highlight_offset = base_radius * 0.16 * fraction
            pygame.draw.circle(
                surface, layer_color,
                (center_x - highlight_offset, center_y - highlight_offset), int(layer_radius),
            )
        pygame.draw.line(surface, (120, 80, 40), (center_x + 2, center_y - 8), (center_x + 6, center_y - 13), 2)
        pygame.draw.circle(surface, (230, 60, 40), (center_x + 6, center_y - 13), 2)

    @staticmethod
    def _draw_fire_icon(surface, center_x, center_y):
        for scale, color in ((1.0, (225, 90, 40)), (0.72, (255, 170, 50)), (0.4, (255, 235, 160))):
            _draw_scaled_polygon(surface, center_x, center_y, FIRE_ICON_POINTS, scale, color)

    @staticmethod
    def _draw_speed_icon(surface, center_x, center_y):
        for scale, color in ((1.15, (200, 150, 20)), (0.95, COLOR_POWERUP_SPEED), (0.55, (255, 255, 220))):
            _draw_scaled_polygon(surface, center_x, center_y, BOLT_ICON_POINTS, scale, color)


def _draw_scaled_polygon(surface, center_x, center_y, points, scale, color):
    scaled_points = [(center_x + x * scale, center_y + y * scale) for x, y in points]
    pygame.draw.polygon(surface, color, scaled_points)


def _blend_colors(color_a, color_b, fraction):
    return tuple(int(color_a[i] + (color_b[i] - color_a[i]) * fraction) for i in range(3))
