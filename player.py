import pygame
from settings import PLAYER_SPEED

class Player:
    def __init__(self, start_pos, controls, sprite_path, size):
        loaded_image = pygame.image.load(sprite_path).convert_alpha()
        self.image = pygame.transform.scale(loaded_image, size)
        self.rect = self.image.get_rect()
        self.rect.topleft = start_pos
        self.controls = controls

    def handle_keyboard_movement(self):
        pressed_keys = pygame.key.get_pressed()

        if pressed_keys[self.controls['up']]:
            self.rect.y -= PLAYER_SPEED
        if pressed_keys[self.controls['down']]:
            self.rect.y += PLAYER_SPEED
        if pressed_keys[self.controls['left']]:
            self.rect.x -= PLAYER_SPEED
        if pressed_keys[self.controls['right']]:
            self.rect.x += PLAYER_SPEED

    def wrap_around_screen(self):
        screen = pygame.display.get_surface()
        screen_width = screen.get_width()
        screen_height = screen.get_height()

        if self.rect.right < 0:
            self.rect.left = screen_width
        elif self.rect.left > screen_width:
            self.rect.right = 0

        if self.rect.bottom < 0:
            self.rect.top = screen_height
        elif self.rect.top > screen_height:
            self.rect.bottom = 0

    def update(self):
        self.handle_keyboard_movement()
        self.wrap_around_screen()

    def draw(self, screen):
        screen.blit(self.image, self.rect)