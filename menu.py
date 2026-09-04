import pygame
from settings import (
    BUTTON_COLOR,
    BUTTON_FONT_SIZE,
    MENU_BACKGROUND_COLOR,
    TEXT_COLOR,
    TITLE_FONT_SIZE,
)


class Button:

    def __init__(self, text, x, y, width, height):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.font = pygame.font.Font(None, BUTTON_FONT_SIZE)

    def draw(self, screen):
        pygame.draw.rect(screen, BUTTON_COLOR, self.rect)

        text_surface = self.font.render(self.text, True, TEXT_COLOR)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def is_clicked(self, mouse_position):
        return self.rect.collidepoint(mouse_position)


class Menu:

    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, TITLE_FONT_SIZE)

        self.continue_button = Button(
            text="CONTINUAR",
            x=300,
            y=250,
            width=200,
            height=50,
        )
        self.settings_button = Button(
            text="AJUSTES",
            x=300,
            y=320,
            width=200,
            height=50,
        )
        self.exit_button = Button(
            text="SALIR",
            x=300,
            y=390,
            width=200,
            height=50,
        )
        self.buttons = [
            self.continue_button,
            self.settings_button,
            self.exit_button,
        ]

    def draw(self):
        self.screen.fill(MENU_BACKGROUND_COLOR)

        title_surface = self.font.render("PAUSA", True, TEXT_COLOR)
        title_rect = title_surface.get_rect(center=(400, 150))
        self.screen.blit(title_surface, title_rect)

        for button in self.buttons:
            button.draw(self.screen)

    def handle_click(self, mouse_position):
        if self.continue_button.is_clicked(mouse_position):
            return "continue"

        if self.settings_button.is_clicked(mouse_position):
            return "Settings window"

        if self.exit_button.is_clicked(mouse_position):
            return "exit"

        return None
