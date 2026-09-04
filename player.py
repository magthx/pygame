import pygame
from settings import (
    PLAYER_SIZE,
    PLAYER_SPEED,
    PLAYER_SPRITE_PATH,
    PLAYER_START_POSITION,
)


class Player:

    def __init__(self):
        loaded_image = pygame.image.load(PLAYER_SPRITE_PATH).convert_alpha()
        self.image = pygame.transform.scale(loaded_image, PLAYER_SIZE)
        self.rect = self.image.get_rect()
        self.rect.topleft = PLAYER_START_POSITION

    def handle_keyboard_movement(self):
        pressed_keys = pygame.key.get_pressed()

        if pressed_keys[pygame.K_w]:
            self.rect.y -= PLAYER_SPEED

        if pressed_keys[pygame.K_s]:
            self.rect.y += PLAYER_SPEED

        if pressed_keys[pygame.K_a]:
            self.rect.x -= PLAYER_SPEED

        if pressed_keys[pygame.K_d]:
            self.rect.x += PLAYER_SPEED

    def update(self):
        self.handle_keyboard_movement()

    def draw(self, screen):
        screen.blit(self.image, self.rect)
