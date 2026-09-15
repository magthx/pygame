import pygame

from direction import Direction

PLAYER_ONE_KEY_TO_DIRECTION = {
    pygame.K_w: Direction.UP,
    pygame.K_s: Direction.DOWN,
    pygame.K_a: Direction.LEFT,
    pygame.K_d: Direction.RIGHT,
}

PLAYER_TWO_KEY_TO_DIRECTION = {
    pygame.K_UP: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
}


def _get_direction_for_keys(key_to_direction):
    pressed_keys = pygame.key.get_pressed()
    for key, direction in key_to_direction.items():
        if pressed_keys[key]:
            return direction
    return None


def get_player_one_direction():
    return _get_direction_for_keys(PLAYER_ONE_KEY_TO_DIRECTION)


def get_player_two_direction():
    return _get_direction_for_keys(PLAYER_TWO_KEY_TO_DIRECTION)
