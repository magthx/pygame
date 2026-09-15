import math

import pygame

from settings import BOMB_FUSE_SECONDS, COLOR_BOMB, COLOR_BOMB_FUSE, TILE_SIZE

COLOR_BOMB_HIGHLIGHT = (110, 115, 125)


class Bomb:
    def __init__(self, col, row, explosion_range, owner=None):
        self.col = col
        self.row = row
        self.timer_seconds_left = BOMB_FUSE_SECONDS
        self.explosion_range = explosion_range
        self.owner = owner
        self.age_seconds = 0.0

    def update(self, elapsed_seconds):
        self.timer_seconds_left -= elapsed_seconds
        self.age_seconds += elapsed_seconds
        return self.timer_seconds_left <= 0

    def draw(self, surface, y_offset):
        center_x = self.col * TILE_SIZE + TILE_SIZE // 2
        center_y = y_offset + self.row * TILE_SIZE + TILE_SIZE // 2

        time_running_out = 1 - self.timer_seconds_left / BOMB_FUSE_SECONDS
        breathe_speed = 5 + time_running_out * 14
        bounce = abs(math.sin(self.age_seconds * breathe_speed))

        base_radius = TILE_SIZE // 3
        squash_x = 1 + 0.10 * bounce
        squash_y = 1 - 0.07 * bounce

        shadow_rect = pygame.Rect(0, 0, base_radius * 1.6 * squash_x, base_radius * 0.55)
        shadow_rect.center = (center_x, center_y + base_radius - 2)
        pygame.draw.ellipse(surface, (30, 85, 40), shadow_rect)

        self._draw_gradient_body(surface, center_x, center_y, base_radius, squash_x, squash_y)

        body_top_y = center_y - base_radius * squash_y
        fuse_tip = (center_x + base_radius // 3, body_top_y - 6)
        pygame.draw.line(surface, (120, 80, 40), (center_x, body_top_y), fuse_tip, 3)

        blink_speed = max(2, int(8 * time_running_out + 2))
        if int(self.timer_seconds_left * blink_speed) % 2 == 0:
            pygame.draw.circle(surface, COLOR_BOMB_FUSE, fuse_tip, 5)
            pygame.draw.circle(surface, (255, 230, 150), fuse_tip, 2)

    @staticmethod
    def _draw_gradient_body(surface, center_x, center_y, base_radius, squash_x, squash_y):
        layer_count = 5
        for layer in range(layer_count):
            fraction = layer / (layer_count - 1)
            layer_radius = base_radius * (1 - fraction * 0.6)
            layer_color = _blend_colors(COLOR_BOMB, COLOR_BOMB_HIGHLIGHT, fraction * 0.85)
            highlight_offset = base_radius * 0.16 * fraction
            rect = pygame.Rect(0, 0, layer_radius * 2 * squash_x, layer_radius * 2 * squash_y)
            rect.center = (center_x - highlight_offset, center_y - highlight_offset)
            pygame.draw.ellipse(surface, layer_color, rect)


def _blend_colors(color_a, color_b, fraction):
    return tuple(int(color_a[i] + (color_b[i] - color_a[i]) * fraction) for i in range(3))
