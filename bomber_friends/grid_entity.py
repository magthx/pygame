import pygame

from settings import TILE_SIZE


class GridEntity:
    def __init__(self, col, row, size, speed):
        self.col = col
        self.row = row
        self.target_col = col
        self.target_row = row
        self.transition_progress = 1.0
        self.size = size
        self.speed = speed
        self.facing = None
        self.walk_time = 0.0

    @property
    def is_moving(self):
        return self.transition_progress < 1.0

    def _cell_top_left_corner(self, col, row):
        x = col * TILE_SIZE + (TILE_SIZE - self.size) / 2
        y = row * TILE_SIZE + (TILE_SIZE - self.size) / 2
        return x, y

    def get_rect(self, y_offset=0):
        start_x, start_y = self._cell_top_left_corner(self.col, self.row)
        if self.is_moving:
            target_x, target_y = self._cell_top_left_corner(self.target_col, self.target_row)
            x = start_x + (target_x - start_x) * self.transition_progress
            y = start_y + (target_y - start_y) * self.transition_progress
        else:
            x, y = start_x, start_y
        return pygame.Rect(round(x), round(y) + y_offset, self.size, self.size)

    def get_cell(self):
        return self.col, self.row

    def get_occupied_cells(self):
        if self.is_moving:
            return {(self.col, self.row), (self.target_col, self.target_row)}
        return {(self.col, self.row)}

    def start_move(self, direction, arena, blocked_cells=None):
        if self.is_moving:
            if self._wants_to_reverse(direction) and not self._reversal_blocked(blocked_cells):
                self._reverse_transition(direction)
            return True

        target_col = self.col + direction.column_delta
        target_row = self.row + direction.row_delta
        if arena.is_solid(target_col, target_row):
            return False
        if blocked_cells and (target_col, target_row) in blocked_cells:
            return False

        self.facing = direction
        self.target_col, self.target_row = target_col, target_row
        self.transition_progress = 0.0
        return True

    def _wants_to_reverse(self, direction):
        return (
            self.facing is not None
            and direction.column_delta == -self.facing.column_delta
            and direction.row_delta == -self.facing.row_delta
        )

    def _reversal_blocked(self, blocked_cells):
        return bool(blocked_cells and (self.col, self.row) in blocked_cells)

    def _reverse_transition(self, direction):
        self.col, self.target_col = self.target_col, self.col
        self.row, self.target_row = self.target_row, self.row
        self.transition_progress = 1 - self.transition_progress
        self.facing = direction

    def advance(self, elapsed_seconds):
        progress_step = (self.speed * elapsed_seconds) / TILE_SIZE
        self.transition_progress = min(1.0, self.transition_progress + progress_step)
        self.walk_time += elapsed_seconds
        if self.transition_progress >= 1.0:
            self.col, self.row = self.target_col, self.target_row
