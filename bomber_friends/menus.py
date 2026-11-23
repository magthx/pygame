import math
import random
from pathlib import Path

import pygame

from characters import CHARACTERS
from direction import Direction
from player import draw_character
from settings import SCREEN_HEIGHT, SCREEN_WIDTH

FONTS_DIR = Path(__file__).parent / "assets" / "fonts"
GOLD = (255, 214, 90)
GOLD_OUTLINE = (150, 70, 10)
TEXT_DIM = (150, 150, 172)
UP_KEYS = (pygame.K_UP, pygame.K_w)
DOWN_KEYS = (pygame.K_DOWN, pygame.K_s)
CONFIRM_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)


def outlined_text(font, text, color, outline, thickness=3):
    base = font.render(text, True, color)
    edge = font.render(text, True, outline)
    shadow = font.render(text, True, (0, 0, 0))
    pad = thickness + 6
    surface = pygame.Surface((base.get_width() + pad * 2, base.get_height() + pad * 2), pygame.SRCALPHA)
    surface.blit(shadow, (pad + 4, pad + 5))
    for dx in (-thickness, 0, thickness):
        for dy in (-thickness, 0, thickness):
            surface.blit(edge, (pad + dx, pad + dy))
    surface.blit(base, (pad, pad))
    return surface


class Menu:
    """Vertical list of (label, action). A label may be a callable so it can show live state (e.g. fullscreen)."""

    def __init__(self, items):
        self.items = items
        self.selected = 0

    def label(self, index):
        label = self.items[index][0]
        return label() if callable(label) else label

    def handle_key(self, key):
        """Returns "move", "select" or None so the caller can play the matching sound."""
        if key in UP_KEYS:
            self.selected = (self.selected - 1) % len(self.items)
            return "move"
        if key in DOWN_KEYS:
            self.selected = (self.selected + 1) % len(self.items)
            return "move"
        if key in CONFIRM_KEYS:
            self.items[self.selected][1]()
            return "select"
        return None


class MenuScreens:
    """Drawing for the title screen, pause menu and the animated backdrop shared with character select."""

    def __init__(self):
        press_start = FONTS_DIR / "PressStart2P-Regular.ttf"
        self.title_font = pygame.font.Font(press_start, 44)
        self.sub_font = pygame.font.Font(press_start, 20)
        self.item_font = pygame.font.Font(press_start, 15)
        self._title = outlined_text(self.title_font, "BOMBER FRIENDS", GOLD, GOLD_OUTLINE, 4)
        self._mini = outlined_text(self.sub_font, "MINI", (245, 245, 250), (60, 60, 90), 3)
        self._pause_title = outlined_text(self.sub_font, "PAUSA", GOLD, GOLD_OUTLINE, 3)
        self._gradient = self._make_gradient()
        self._vignette = self._make_vignette()
        self._dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        rng = random.Random(11)
        self._bombs = [(rng.uniform(0, SCREEN_WIDTH), rng.uniform(0, SCREEN_HEIGHT), rng.uniform(14, 34),
                        rng.uniform(10, 28), rng.uniform(0, math.tau)) for _ in range(12)]

    # ---- backdrop ----------------------------------------------------------
    @staticmethod
    def _make_gradient():
        surface = pygame.Surface((1, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            mix = y / SCREEN_HEIGHT
            surface.set_at((0, y), (int(16 + 22 * mix), int(18 + 8 * mix), int(34 + 30 * mix)))
        return pygame.transform.scale(surface, (SCREEN_WIDTH, SCREEN_HEIGHT))

    @staticmethod
    def _make_vignette():
        small = pygame.Surface((48, 30), pygame.SRCALPHA)
        for x in range(48):
            for y in range(30):
                distance = min(1.0, math.hypot((x / 47 - 0.5) * 2, (y / 29 - 0.5) * 2) / 1.3)
                small.set_at((x, y), (0, 0, 0, int(150 * distance ** 2)))
        return pygame.transform.smoothscale(small, (SCREEN_WIDTH, SCREEN_HEIGHT))

    def draw_background(self, surface, age):
        surface.blit(self._gradient, (0, 0))
        for x0, y0, radius, speed, phase in self._bombs:  # bombs drifting upward, fuses sparking
            y = (y0 - speed * age) % (SCREEN_HEIGHT + 80) - 40
            x = x0 + 12 * math.sin(phase + age * 0.8)
            pygame.draw.circle(surface, (24, 24, 38), (x, y), radius)
            pygame.draw.circle(surface, (46, 48, 76), (x - radius * 0.3, y - radius * 0.3), radius * 0.28)
            spark = 0.5 + 0.5 * math.sin(age * 9 + phase)
            pygame.draw.circle(surface, (255, int(110 + 100 * spark), 40), (x + radius * 0.55, y - radius * 0.95), 2 + spark * 2)
        surface.blit(self._vignette, (0, 0))

    # ---- widgets -----------------------------------------------------------
    def draw_menu(self, surface, menu, center_x, top_y, age, width=440):
        item_height, gap = 48, 10
        pulse = 0.5 + 0.5 * math.sin(age * 5)
        for index in range(len(menu.items)):
            rect = pygame.Rect(0, 0, width, item_height)
            rect.midtop = (center_x, top_y + index * (item_height + gap))
            is_selected = index == menu.selected
            plate = pygame.Surface(rect.size, pygame.SRCALPHA)
            if is_selected:
                pygame.draw.rect(plate, (46, 38, 84, 225), plate.get_rect(), border_radius=10)
                pygame.draw.rect(plate, (*GOLD, int(170 + 85 * pulse)), plate.get_rect(), width=3, border_radius=10)
            else:
                pygame.draw.rect(plate, (14, 14, 26, 170), plate.get_rect(), border_radius=10)
                pygame.draw.rect(plate, (72, 72, 100, 255), plate.get_rect(), width=2, border_radius=10)
            surface.blit(plate, rect)

            text = self.item_font.render(menu.label(index), True, (255, 255, 255) if is_selected else TEXT_DIM)
            surface.blit(text, text.get_rect(center=rect.center))
            if is_selected:
                bob = math.sin(age * 8) * 3
                tip_x, mid_y = rect.left + 20 + bob, rect.centery
                pygame.draw.polygon(surface, GOLD, [(tip_x, mid_y - 8), (tip_x, mid_y + 8), (tip_x + 12, mid_y)])

    def _sprite(self, character, age, phase, scale=2.6):
        size, margin = 40, 14
        canvas = pygame.Surface((size + margin * 2, size + margin * 2), pygame.SRCALPHA)
        draw_character(canvas, pygame.Rect(margin, margin, size, size), character, facing=Direction.DOWN,
                       moving=True, step_progress=(age * 2.2 + phase) % 1.0, step_parity=int(age * 2.2 + phase) % 2)
        return pygame.transform.smoothscale(canvas, (int(canvas.get_width() * scale), int(canvas.get_height() * scale)))

    # ---- screens -----------------------------------------------------------
    def draw_title(self, surface, age, menu):
        self.draw_background(surface, age)
        bob = math.sin(age * 2) * 6
        surface.blit(self._mini, self._mini.get_rect(center=(SCREEN_WIDTH // 2, 112 + bob * 0.5)))
        title_rect = self._title.get_rect(center=(SCREEN_WIDTH // 2, 178 + bob))
        surface.blit(self._title, title_rect)

        for character, side in ((CHARACTERS[0], -1), (CHARACTERS[1], 1)):
            hop = abs(math.sin(age * 4 + (0 if side < 0 else 1.2))) * 16
            sprite = self._sprite(character, age, 0 if side < 0 else 0.5)
            center_x = SCREEN_WIDTH // 2 + side * 380
            surface.blit(sprite, sprite.get_rect(center=(center_x, 190 - hop)))

        self.draw_menu(surface, menu, SCREEN_WIDTH // 2, 300, age)

    def draw_pause(self, surface, age, menu):
        self._dim.fill((4, 4, 12, 185))
        surface.blit(self._dim, (0, 0))
        item_count = len(menu.items)
        panel = pygame.Rect(0, 0, 520, 130 + item_count * 58)
        panel.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        plate = pygame.Surface(panel.size, pygame.SRCALPHA)
        pygame.draw.rect(plate, (12, 12, 24, 235), plate.get_rect(), border_radius=16)
        pygame.draw.rect(plate, (*GOLD, 255), plate.get_rect(), width=3, border_radius=16)
        surface.blit(plate, panel)
        surface.blit(self._pause_title, self._pause_title.get_rect(center=(panel.centerx, panel.top + 50)))
        self.draw_menu(surface, menu, panel.centerx, panel.top + 100, age, width=440)
