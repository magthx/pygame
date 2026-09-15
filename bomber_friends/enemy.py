import math
import random

import pygame

from direction import Direction
from grid_entity import GridEntity
from settings import ENEMY_COLORS, ENEMY_SIZE, ENEMY_SPEED


class Enemy(GridEntity):
    def __init__(self, col, row, color_index=0):
        super().__init__(col, row, size=ENEMY_SIZE, speed=ENEMY_SPEED)
        self.facing = random.choice(list(Direction))
        self.body_color, self.outline_color, self.glow_color = ENEMY_COLORS[color_index % len(ENEMY_COLORS)]
        self.time_alive = 0.0
        self.jitter_phase = random.uniform(0, 2 * math.pi)
        self.spike_offsets = [random.uniform(-1, 1) for _ in range(12)]
        self.tooth_offsets = [random.uniform(0.4, 1.0) for _ in range(7)]

    def update(self, elapsed_seconds, arena, blocked_cells=None):
        self.time_alive += elapsed_seconds

        if self.is_moving:
            self.advance(elapsed_seconds)
            return

        blocked_cells = blocked_cells or ()

        def cell_is_free(direction):
            next_col = self.col + direction.column_delta
            next_row = self.row + direction.row_delta
            if arena.is_solid(next_col, next_row):
                return False
            return (next_col, next_row) not in blocked_cells

        free_directions = [direction for direction in Direction if cell_is_free(direction)]
        if not free_directions:
            return

        if self.facing in free_directions and random.random() < 0.65:
            chosen_direction = self.facing
        else:
            chosen_direction = random.choice(free_directions)

        if self.start_move(chosen_direction, arena, blocked_cells):
            self.advance(elapsed_seconds)

    def draw(self, surface, y_offset):
        rect = self.get_rect(y_offset=y_offset)
        radius = rect.width // 2

        jitter_x = math.sin(self.time_alive * 5.2 + self.jitter_phase) * radius * 0.06
        jitter_y = math.cos(self.time_alive * 4.3 + self.jitter_phase * 1.3) * radius * 0.05
        pulse = 1.0 + 0.06 * math.sin(self.time_alive * 3.1 + self.jitter_phase)

        center_x = rect.centerx + jitter_x
        dome_center_y = rect.centery - rect.height * 0.08 + jitter_y

        shadow_rect = pygame.Rect(0, 0, int(radius * 1.5), int(radius * 0.5))
        shadow_rect.center = (rect.centerx, rect.bottom - 1)
        pygame.draw.ellipse(surface, (20, 55, 28), shadow_rect)

        self._draw_tendrils(surface, center_x, dome_center_y, radius * pulse)
        self._draw_jagged_head(surface, center_x, dome_center_y, radius * pulse)
        self._draw_face(surface, center_x, dome_center_y, radius * pulse)

    def _draw_tendrils(self, surface, center_x, dome_center_y, radius):
        tendril_count = 6
        points = [(center_x - radius, dome_center_y)]
        for index in range(tendril_count + 1):
            fraction_across = index / tendril_count
            x = center_x - radius + fraction_across * radius * 2
            if self.is_moving:
                wave = math.sin(self.walk_time * 9 + index * 1.7) * 3
            else:
                wave = math.sin(self.time_alive * 2.4 + index * 1.7) * 2
            depth = radius * (0.95 if index % 2 == 0 else 0.45)
            points.append((x, dome_center_y + depth + wave))
        points.append((center_x + radius, dome_center_y))

        pygame.draw.polygon(surface, self.body_color, points)
        pygame.draw.lines(surface, self.outline_color, False, points[1:-1], 2)

    def _draw_jagged_head(self, surface, center_x, dome_center_y, radius):
        point_count = len(self.spike_offsets)
        points = []
        for index, offset in enumerate(self.spike_offsets):
            angle = (index / point_count) * 2 * math.pi
            wobble = math.sin(self.time_alive * 1.7 + index) * 0.05
            jag_radius = radius * (1.0 + offset * 0.14 + wobble)
            points.append((
                center_x + math.cos(angle) * jag_radius,
                dome_center_y + math.sin(angle) * jag_radius * 0.9,
            ))
        pygame.draw.polygon(surface, self.body_color, points)
        pygame.draw.polygon(surface, self.outline_color, points, 2)

    def _draw_face(self, surface, center_x, dome_center_y, radius):
        eye_y = dome_center_y - radius * 0.05
        for side in (-1, 1):
            eye_x = center_x + side * radius * 0.42
            self._draw_eye(surface, eye_x, eye_y, 7, 4, 2)
            brow_start = (eye_x - side * 7, eye_y - 9)
            brow_end = (eye_x + side * 6, eye_y - 3)
            pygame.draw.line(surface, self.outline_color, brow_start, brow_end, 3)

        third_eye_pulse = 0.7 + 0.3 * abs(math.sin(self.time_alive * 2.6 + self.jitter_phase))
        self._draw_eye(
            surface, center_x + radius * 0.12, dome_center_y - radius * 0.62,
            int(4 * third_eye_pulse) + 2, int(2.5 * third_eye_pulse) + 1, 1,
        )

        mouth_y = dome_center_y + radius * 0.38
        interior_points = [(center_x - radius * 0.48, mouth_y - 4)]
        teeth_points = []
        tooth_count = len(self.tooth_offsets)
        for index, depth_factor in enumerate(self.tooth_offsets):
            x = center_x - radius * 0.48 + index * (radius * 0.96 / (tooth_count - 1))
            y = mouth_y + (8 * depth_factor if index % 2 == 0 else -5 * depth_factor)
            teeth_points.append((x, y))
        interior_points.extend(teeth_points)
        interior_points.append((center_x + radius * 0.48, mouth_y - 4))
        pygame.draw.polygon(surface, (60, 5, 8), interior_points)
        pygame.draw.lines(surface, (250, 245, 235), False, teeth_points, 2)

    def _draw_eye(self, surface, eye_x, eye_y, glow_radius, white_radius, pupil_radius):
        pygame.draw.circle(surface, self.glow_color, (int(eye_x), int(eye_y)), glow_radius)
        pygame.draw.circle(surface, (255, 255, 255), (int(eye_x), int(eye_y)), white_radius)
        pygame.draw.circle(surface, (10, 10, 10), (int(eye_x), int(eye_y)), pupil_radius)
