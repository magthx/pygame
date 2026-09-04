import pygame
from menu import Menu
from player import Player
from settings import BACKGROUND_COLOR, FPS, HEIGHT, TITLE, WIDTH


class Game:

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.player = Player()
        self.menu = Menu(self.screen)

        self.running = True
        self.paused = False

    def toggle_pause(self):
        self.paused = not self.paused

    def open_settings_window(self):
        pass

    def handle_menu_click(self, click_position):
        selected_action = self.menu.handle_click(click_position)

        if selected_action == "continue":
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

    def draw(self):
        if self.paused:
            self.menu.draw()
        else:
            self.screen.fill(BACKGROUND_COLOR)
            self.player.draw(self.screen)

        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
