import math

import pygame

from settings import COLOR_EXPLOSION, COLOR_EXPLOSION_CORE, EXPLOSION_DURATION, TILE_SIZE

DIRECTIONS = [(0, -1), (0, 1), (-1, 0), (1, 0)]

COLOR_EXPLOSION_MID = (255, 200, 40)


class Explosion:
    def __init__(self, center_col, center_row, arena, explosion_range):
        self.seconds_left = EXPLOSION_DURATION
        self.duration_seconds = EXPLOSION_DURATION
        self.center_cell = (center_col, center_row)
        self.age_seconds = 0.0
        self.affected_cells, self.arm_reach_by_direction, self.destroyed_cells = self._compute_reach(
            center_col, center_row, arena, explosion_range,
        )

    def _compute_reach(self, center_col, center_row, arena, explosion_range):
        affected_cells = [(center_col, center_row)]
        arm_reach_by_direction = {}
        destroyed_cells = []

        for delta_col, delta_row in DIRECTIONS:
            cells_reached = 0
            for step in range(1, explosion_range + 1):
                col = center_col + delta_col * step
                row = center_row + delta_row * step
                if arena.is_wall(col, row):
                    break
                affected_cells.append((col, row))
                cells_reached += 1
                if arena.is_block(col, row):
                    arena.destroy_block(col, row)
                    destroyed_cells.append((col, row))
                    break
            arm_reach_by_direction[(delta_col, delta_row)] = cells_reached

        return affected_cells, arm_reach_by_direction, destroyed_cells

    def update(self, elapsed_seconds):
        self.seconds_left -= elapsed_seconds
        self.age_seconds += elapsed_seconds
        return self.seconds_left <= 0

    def hits(self, entity):
        return bool(entity.get_occupied_cells() & set(self.affected_cells))

    def draw(self, surface, y_offset):
        life_fraction_elapsed = 1 - max(0.0, self.seconds_left / self.duration_seconds)

        if life_fraction_elapsed < 0.15:
            size_envelope = life_fraction_elapsed / 0.15
        elif life_fraction_elapsed > 0.75:
            size_envelope = max(0.0, (1 - life_fraction_elapsed) / 0.25)
        else:
            size_envelope = 1.0

        center_x = self.center_cell[0] * TILE_SIZE + TILE_SIZE / 2
        center_y = y_offset + self.center_cell[1] * TILE_SIZE + TILE_SIZE / 2
        arm_lengths = {
            direction: cells_reached * TILE_SIZE * size_envelope
            for direction, cells_reached in self.arm_reach_by_direction.items()
        }

        self._draw_layer(surface, center_x, center_y, arm_lengths, half_thickness=TILE_SIZE * 0.30,
                          color=COLOR_EXPLOSION, jitter=4.5, phase=self.age_seconds * 16)
        self._draw_layer(surface, center_x, center_y, {d: v * 0.82 for d, v in arm_lengths.items()},
                          half_thickness=TILE_SIZE * 0.22, color=COLOR_EXPLOSION_MID,
                          jitter=2.5, phase=self.age_seconds * 20 + 10)
        self._draw_layer(surface, center_x, center_y, {d: v * 0.6 for d, v in arm_lengths.items()},
                          half_thickness=TILE_SIZE * 0.14, color=COLOR_EXPLOSION_CORE,
                          jitter=1.5, phase=self.age_seconds * 24 + 20)

    @staticmethod
    def _draw_layer(surface, center_x, center_y, arm_lengths, half_thickness, color, jitter, phase):
        length_up = arm_lengths[(0, -1)]
        length_down = arm_lengths[(0, 1)]
        length_left = arm_lengths[(-1, 0)]
        length_right = arm_lengths[(1, 0)]

        points = [
            (center_x - half_thickness, center_y - length_up),
            (center_x + half_thickness, center_y - length_up),
            (center_x + half_thickness, center_y - half_thickness),
            (center_x + length_right, center_y - half_thickness),
            (center_x + length_right, center_y + half_thickness),
            (center_x + half_thickness, center_y + half_thickness),
            (center_x + half_thickness, center_y + length_down),
            (center_x - half_thickness, center_y + length_down),
            (center_x - half_thickness, center_y + half_thickness),
            (center_x - length_left, center_y + half_thickness),
            (center_x - length_left, center_y - half_thickness),
            (center_x - half_thickness, center_y - half_thickness),
        ]

        wobbly_points = [
            (
                point_x + jitter * math.sin(phase + index * 1.9),
                point_y + jitter * math.cos(phase * 1.3 + index * 2.6),
            )
            for index, (point_x, point_y) in enumerate(points)
        ]
        pygame.draw.polygon(surface, color, wobbly_points)
