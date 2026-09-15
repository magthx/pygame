import math

import pygame

from direction import Direction
from grid_entity import GridEntity
from settings import EXPLOSION_RANGE, PLAYER_SIZE, PLAYER_SPEED


class Player(GridEntity):
    def __init__(self, col, row, character):
        super().__init__(col, row, size=PLAYER_SIZE, speed=PLAYER_SPEED)
        self.character = character
        self.facing = Direction.DOWN

        self.max_bombs = 1
        self.explosion_range = EXPLOSION_RANGE

    def move(self, direction, elapsed_seconds, arena, blocked_cells=None):
        if self.is_moving:
            self.advance(elapsed_seconds)
            return
        if direction is None:
            return
        if self.start_move(direction, arena, blocked_cells):
            self.advance(elapsed_seconds)

    def draw(self, surface, y_offset):
        rect = self.get_rect(y_offset=y_offset)
        draw_character(
            surface, rect, self.character, self.facing,
            moving=self.is_moving,
            step_progress=self.transition_progress,
            step_parity=(self.col + self.row) % 2,
        )


def draw_character(surface, rect, character, facing=Direction.DOWN, moving=False,
                    step_progress=1.0, step_parity=0):
    center_x = rect.centerx
    radius = rect.width // 2

    stride_phase = math.sin(step_progress * math.pi) if moving else 0.0
    stride = stride_phase * (1 if step_parity == 0 else -1)
    bounce = stride_phase * radius * 0.10

    forward_x, forward_y = facing.column_delta, facing.row_delta

    head_center = (center_x, rect.centery - radius * 0.16 - bounce)
    torso_center = (center_x, rect.bottom - radius * 0.58 - bounce)

    shadow_rect = pygame.Rect(0, 0, int(radius * 1.7), int(radius * 0.6))
    shadow_rect.center = (center_x, rect.bottom - 2)
    pygame.draw.ellipse(surface, (35, 95, 45), shadow_rect)

    _draw_legs(surface, torso_center, radius, character, forward_x, forward_y, stride)
    _draw_arms(surface, torso_center, radius, character, forward_x, forward_y, -stride)
    _draw_torso(surface, torso_center, radius, character)
    _draw_head(surface, head_center, radius, character, facing)
    _draw_accessory(surface, character, head_center, radius)


def _draw_legs(surface, torso_center, radius, character, forward_x, forward_y, stride):
    torso_x, torso_y = torso_center
    reach = radius * 0.34 * stride
    for side in (-1, 1):
        foot_x = torso_x + side * radius * 0.32 + forward_x * reach * side
        foot_y = torso_y + radius * 0.62 + forward_y * reach * side
        foot_rect = pygame.Rect(0, 0, 11, 9)
        foot_rect.center = (foot_x, foot_y)
        pygame.draw.ellipse(surface, character.outline_color, foot_rect)


def _draw_arms(surface, torso_center, radius, character, forward_x, forward_y, stride):
    torso_x, torso_y = torso_center
    reach = radius * 0.32 * stride
    for side in (-1, 1):
        shoulder = (torso_x + side * radius * 0.62, torso_y - radius * 0.12)
        hand = (
            torso_x + side * radius * 0.95 + forward_x * reach * side,
            torso_y + radius * 0.18 + forward_y * reach * side,
        )
        pygame.draw.line(surface, character.outline_color, shoulder, hand, 4)
        pygame.draw.circle(surface, character.body_color, (int(hand[0]), int(hand[1])), 5)
        pygame.draw.circle(surface, character.outline_color, (int(hand[0]), int(hand[1])), 5, 1)


def _draw_torso(surface, torso_center, radius, character):
    torso_rect = pygame.Rect(0, 0, int(radius * 1.5), int(radius * 1.1))
    torso_rect.center = torso_center
    pygame.draw.ellipse(surface, character.body_color, torso_rect)
    pygame.draw.ellipse(surface, character.outline_color, torso_rect, 2)

    belly_rect = torso_rect.inflate(-int(radius * 0.7), -int(radius * 0.55))
    belly_rect.centery = torso_rect.centery + radius * 0.08
    pygame.draw.ellipse(surface, character.accent_color, belly_rect)


def _draw_head(surface, head_center, radius, character, facing):
    head_x, head_y = int(head_center[0]), int(head_center[1])

    pygame.draw.circle(surface, character.body_color, (head_x, head_y), radius)
    highlight_center = (head_x - radius * 0.28, head_y - radius * 0.3)
    pygame.draw.circle(surface, _lighten(character.body_color, 35), highlight_center, radius * 0.55)
    pygame.draw.circle(surface, character.outline_color, (head_x, head_y), radius, 3)

    eye_offset_x = facing.column_delta * 4
    eye_offset_y = facing.row_delta * 4
    eye_y = head_y - radius // 4
    for side in (-1, 1):
        eye_x = head_x + side * (radius // 2) + eye_offset_x
        brow_y = eye_y - 8
        pygame.draw.line(
            surface, character.outline_color,
            (eye_x - 5, brow_y + 2), (eye_x + 5, brow_y - 1), 2,
        )
        pygame.draw.circle(surface, (255, 255, 255), (eye_x, eye_y), 6)
        pupil_x = eye_x + (eye_offset_x // 2 if eye_offset_x else 0)
        pupil_y = eye_y + (eye_offset_y // 2 if eye_offset_y else 0)
        pygame.draw.circle(surface, (20, 20, 20), (pupil_x, pupil_y), 3)

    mouth_rect = pygame.Rect(0, 0, radius * 0.7, radius * 0.5)
    mouth_rect.center = (head_x, head_y + radius * 0.32)
    pygame.draw.arc(surface, character.outline_color, mouth_rect, math.pi * 1.15, math.pi * 1.85, 2)


def _draw_accessory(surface, character, head_center, radius):
    head_x, head_y = head_center
    kind = character.accessory
    outline = character.outline_color
    accent = character.accent_color
    body = character.body_color

    if kind == "mohawk":
        spike_heights = (0.35, 0.55, 0.55, 0.35)
        for index, height_factor in enumerate(spike_heights):
            fraction = index / (len(spike_heights) - 1)
            x = head_x - radius * 0.55 + fraction * radius * 1.1
            base_y = head_y - radius * 0.78
            tip_y = base_y - radius * height_factor
            points = [(x - 4, base_y), (x + 4, base_y), (x, tip_y)]
            pygame.draw.polygon(surface, body, points)
            pygame.draw.polygon(surface, outline, points, 1)

    elif kind == "cap":
        cap_rect = pygame.Rect(0, 0, radius * 1.7, radius * 0.9)
        cap_rect.center = (head_x, head_y - radius * 0.55)
        pygame.draw.ellipse(surface, outline, cap_rect)
        brim_rect = pygame.Rect(0, 0, radius * 0.9, radius * 0.35)
        brim_rect.center = (head_x + radius * 0.55, head_y - radius * 0.35)
        pygame.draw.ellipse(surface, outline, brim_rect)

    elif kind == "bandana":
        pygame.draw.polygon(surface, accent, [
            (head_x - radius * 0.5, head_y - radius * 0.55),
            (head_x + radius * 0.5, head_y - radius * 0.55),
            (head_x, head_y - radius * 0.95),
        ])
        pygame.draw.polygon(surface, outline, [
            (head_x + radius * 0.35, head_y - radius * 0.7),
            (head_x + radius * 0.65, head_y - radius * 0.55),
            (head_x + radius * 0.5, head_y - radius * 0.3),
        ])

    elif kind == "antenna":
        for side in (-1, 1):
            base = (head_x + side * radius * 0.2, head_y - radius * 0.85)
            tip = (head_x + side * radius * 0.4, head_y - radius * 1.2)
            pygame.draw.line(surface, outline, base, tip, 2)
            pygame.draw.circle(surface, accent, (int(tip[0]), int(tip[1])), 3)

    elif kind == "horns":
        for side in (-1, 1):
            points = [
                (head_x + side * radius * 0.55, head_y - radius * 0.55),
                (head_x + side * radius * 0.85, head_y - radius * 1.05),
                (head_x + side * radius * 0.3, head_y - radius * 0.65),
            ]
            pygame.draw.polygon(surface, outline, points)

    elif kind == "bow":
        bow_x, bow_y = head_x + radius * 0.55, head_y - radius * 0.65
        pygame.draw.polygon(surface, accent, [(bow_x - 8, bow_y - 6), (bow_x - 8, bow_y + 6), (bow_x, bow_y)])
        pygame.draw.polygon(surface, accent, [(bow_x + 8, bow_y - 6), (bow_x + 8, bow_y + 6), (bow_x, bow_y)])
        pygame.draw.circle(surface, outline, (int(bow_x), int(bow_y)), 3)


def _lighten(color, amount):
    return tuple(min(255, channel + amount) for channel in color)
