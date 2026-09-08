import pygame
from menu import Menu
from player import Player
from settings import (
    BACKGROUND_COLOR,
    FPS,
    HEIGHT,
    TITLE,
    WIDTH,
    PLAYER_SPRITE_PATH,
    PLAYER2_SPRITE_PATH,
    PLAYER_SIZE
)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.menu = Menu(self.screen)
        self.running = True
        self.paused = False
        self.game_over = False

        self.reset_game()

    def reset_game(self):
        p1_controls = {
            'up': pygame.K_w,
            'down': pygame.K_s,
            'left': pygame.K_a,
            'right': pygame.K_d
        }

        p2_controls = {
            'up': pygame.K_UP,
            'down': pygame.K_DOWN,
            'left': pygame.K_LEFT,
            'right': pygame.K_RIGHT
        }

        self.player = Player((100, 100), p1_controls, PLAYER_SPRITE_PATH, PLAYER_SIZE)
        self.player2 = Player((300, 100), p2_controls, PLAYER2_SPRITE_PATH, (100, 100))

    def toggle_pause(self):
        self.paused = not self.paused

    def open_settings_window(self):
        pass

    def handle_menu_click(self, click_position):
        selected_action = self.menu.handle_click(click_position)

        if selected_action == "continue":
            if self.game_over:
                self.reset_game()
                self.game_over = False
            self.paused = False
        elif selected_action == "Settings window":
            self.open_settings_window()
        elif selected_action == "exit":
            self.running = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.toggle_pause()
            elif event.type == pygame.MOUSEBUTTONDOWN and self.paused:
                self.handle_menu_click(event.pos)

    def update(self):
        if not self.paused:
            self.player.update()
            self.player2.update()

            if self.player.rect.colliderect(self.player2.rect):
                self.game_over = True
                self.paused = True

    def draw(self):
        if self.paused:
            self.menu.draw()
        else:
            self.screen.fill(BACKGROUND_COLOR)
            self.player.draw(self.screen)
            self.player2.draw(self.screen)

        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()