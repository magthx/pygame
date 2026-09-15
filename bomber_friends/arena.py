import random

import pygame

from settings import COLS, ROWS, TILE_SIZE, COLOR_FLOOR, COLOR_WALL, COLOR_BLOCK, COLOR_BLOCK_EDGE

EMPTY = "empty"
WALL = "wall"
BLOCK = "block"

PLAYER_ONE_SPAWN = (1, 1)
PLAYER_TWO_SPAWN = (COLS - 2, ROWS - 2)
_MID_ROW = ROWS // 2 if (ROWS // 2) % 2 == 1 else ROWS // 2 - 1
ENEMY_SPAWN_CELLS = [
    (COLS - 2, 1),
    (1, ROWS - 2),
    (COLS - 2, _MID_ROW),
    (1, _MID_ROW),
]


class Arena:
    def __init__(self, seed=None):
        self.grid = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]
        self.enemy_spawns = ENEMY_SPAWN_CELLS
        self.player_one_spawn = PLAYER_ONE_SPAWN
        self.player_two_spawn = PLAYER_TWO_SPAWN
        self._build(seed)
        self._build_textures()

    def _build(self, seed):
        random_generator = random.Random(seed)

        for row in range(ROWS):
            for col in range(COLS):
                is_border = row == 0 or col == 0 or row == ROWS - 1 or col == COLS - 1
                is_pillar = row % 2 == 0 and col % 2 == 0
                if is_border or is_pillar:
                    self.grid[row][col] = WALL

        player_one_col, player_one_row = self.player_one_spawn
        player_two_col, player_two_row = self.player_two_spawn
        safe_cells = (
            {(player_one_col, player_one_row), (player_one_col, player_one_row + 1), (player_one_col + 1, player_one_row)}
            | {(player_two_col, player_two_row), (player_two_col, player_two_row - 1), (player_two_col - 1, player_two_row)}
            | set(self.enemy_spawns)
        )

        for row in range(ROWS):
            for col in range(COLS):
                if self.grid[row][col] != EMPTY:
                    continue
                if (col, row) in safe_cells:
                    continue
                if random_generator.random() < 0.65:
                    self.grid[row][col] = BLOCK

    def _build_textures(self):
        self.floor_tiles = {}
        self.block_tiles = {}
        for row in range(ROWS):
            for col in range(COLS):
                self.floor_tiles[(col, row)] = _make_grass_tile(col, row)
                if self.grid[row][col] == BLOCK:
                    self.block_tiles[(col, row)] = _make_brick_tile(col, row)

    def is_inside(self, col, row):
        return 0 <= col < COLS and 0 <= row < ROWS

    def is_wall(self, col, row):
        return not self.is_inside(col, row) or self.grid[row][col] == WALL

    def is_block(self, col, row):
        return self.is_inside(col, row) and self.grid[row][col] == BLOCK

    def is_solid(self, col, row):
        return self.is_wall(col, row) or self.is_block(col, row)

    def destroy_block(self, col, row):
        if self.is_block(col, row):
            self.grid[row][col] = EMPTY
            return True
        return False

    def count_blocks(self):
        return sum(row.count(BLOCK) for row in self.grid)

    def draw(self, surface, y_offset):
        for row in range(ROWS):
            for col in range(COLS):
                pos = (col * TILE_SIZE, y_offset + row * TILE_SIZE)
                cell = self.grid[row][col]
                if cell == WALL:
                    rect = pygame.Rect(pos, (TILE_SIZE, TILE_SIZE))
                    surface.blit(self.floor_tiles[(col, row)], pos)
                    self._draw_wall(surface, rect)
                elif cell == BLOCK:
                    surface.blit(self.floor_tiles[(col, row)], pos)
                    surface.blit(self.block_tiles[(col, row)], pos)
                else:
                    surface.blit(self.floor_tiles[(col, row)], pos)

    @staticmethod
    def _draw_wall(surface, rect):
        pygame.draw.rect(surface, COLOR_WALL, rect)
        highlight = _lighten(COLOR_WALL, 35)
        shadow = _darken(COLOR_WALL, 35)
        pygame.draw.rect(surface, highlight, (rect.x, rect.y, rect.width, 4))
        pygame.draw.rect(surface, highlight, (rect.x, rect.y, 4, rect.height))
        pygame.draw.rect(surface, shadow, (rect.x, rect.bottom - 4, rect.width, 4))
        pygame.draw.rect(surface, shadow, (rect.right - 4, rect.y, 4, rect.height))

        rivet_color = _darken(COLOR_WALL, 50)
        rivet_shine = _lighten(COLOR_WALL, 55)
        margin = 9
        for rivet_x, rivet_y in (
            (rect.left + margin, rect.top + margin),
            (rect.right - margin, rect.top + margin),
            (rect.left + margin, rect.bottom - margin),
            (rect.right - margin, rect.bottom - margin),
        ):
            pygame.draw.circle(surface, rivet_color, (rivet_x, rivet_y), 3)
            pygame.draw.circle(surface, rivet_shine, (rivet_x - 1, rivet_y - 1), 1)


def _make_grass_tile(col, row):
    random_generator = random.Random((col * 92821) ^ (row * 68917) ^ 0xA5)
    tile = pygame.Surface((TILE_SIZE, TILE_SIZE))

    base_color = COLOR_FLOOR if (col + row) % 2 == 0 else _darken(COLOR_FLOOR, 8)
    for y in range(TILE_SIZE):
        row_shade = _lighten(base_color, int(4 * (1 - y / TILE_SIZE)))
        pygame.draw.line(tile, row_shade, (0, y), (TILE_SIZE, y))

    for _ in range(16):
        blade_x = random_generator.randint(1, TILE_SIZE - 2)
        blade_y = random_generator.randint(1, TILE_SIZE - 2)
        blade_length = random_generator.randint(3, 7)
        blade_lean = random_generator.randint(-2, 2)
        if random_generator.random() < 0.55:
            blade_shade = _lighten(base_color, random_generator.randint(12, 34))
        else:
            blade_shade = _darken(base_color, random_generator.randint(10, 26))
        pygame.draw.line(tile, blade_shade, (blade_x, blade_y), (blade_x + blade_lean, blade_y - blade_length), 1)

    return tile


def _make_brick_tile(col, row):
    random_generator = random.Random((col * 40361) ^ (row * 26161) ^ 0x5A)
    tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
    tile.fill(COLOR_BLOCK_EDGE)

    brick_width = TILE_SIZE // 2
    brick_height = TILE_SIZE // 4
    mortar_thickness = 3

    brick_row_index = 0
    y = 0
    while y < TILE_SIZE:
        row_offset = -brick_width // 2 if brick_row_index % 2 else 0
        x = row_offset
        while x < TILE_SIZE:
            brick_shade = _lighten(COLOR_BLOCK, random_generator.randint(-18, 18))
            brick_rect = pygame.Rect(
                x + mortar_thickness, y + mortar_thickness,
                brick_width - mortar_thickness, brick_height - mortar_thickness,
            )
            brick_rect = brick_rect.clip(pygame.Rect(0, 0, TILE_SIZE, TILE_SIZE))
            if brick_rect.width > 0 and brick_rect.height > 0:
                pygame.draw.rect(tile, brick_shade, brick_rect, border_radius=2)
                pygame.draw.line(tile, _lighten(brick_shade, 30), brick_rect.topleft,
                                  (brick_rect.right, brick_rect.top), 1)
            x += brick_width
        y += brick_height
        brick_row_index += 1

    pygame.draw.rect(tile, COLOR_BLOCK_EDGE, tile.get_rect(), 3)
    return tile


def _lighten(color, amount):
    return tuple(min(255, channel + amount) for channel in color)


def _darken(color, amount):
    return tuple(max(0, channel - amount) for channel in color)
