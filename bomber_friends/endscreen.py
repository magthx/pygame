import math
from pathlib import Path

import pygame

from direction import Direction
from player import draw_character
from settings import SCREEN_HEIGHT, SCREEN_WIDTH

FONTS_DIR = Path(__file__).parent / "assets" / "fonts"
GOLD = (255, 214, 90)
GOLD_OUTLINE = (150, 70, 10)
TIE_COLOR = (205, 205, 215)
TIE_OUTLINE = (70, 70, 85)
TEXT_DIM = (170, 170, 185)

BAND_CENTER_Y = 380
BAND_HEIGHT = 180


def _clamp01(value):
    return max(0.0, min(1.0, value))


def _ease_out_cubic(x):
    return 1 - (1 - x) ** 3


def _ease_out_back(x):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


class EndScreen:
    """Round-over screen: fading vignette, sliding banner, pop-in title, dancing winner, scoreboard."""

    def __init__(self):
        self.big_font = pygame.font.Font(FONTS_DIR / "PressStart2P-Regular.ttf", 52)
        self.mid_font = pygame.font.Font(FONTS_DIR / "PressStart2P-Regular.ttf", 16)
        self.small_font = pygame.font.Font(FONTS_DIR / "PressStart2P-Regular.ttf", 11)
        self.body_font = pygame.font.Font(FONTS_DIR / "VT323-Regular.ttf", 28)
        self._dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self._vignette = self._make_vignette()
        self._title_cache = {}

    # ---- public ----------------------------------------------------------
    def draw(self, surface, age, winners, player_characters, wins, duration_seconds, enemies_defeated):
        """winners: list of player numbers (1/2); two entries means a tie. player_characters: (char1, char2)."""
        is_tie = len(winners) != 1
        winner_characters = [player_characters[number - 1] for number in winners]

        fade = _clamp01(age / 0.5)
        self._dim.fill((0, 0, 0, int(150 * fade)))
        surface.blit(self._dim, (0, 0))
        self._vignette.set_alpha(int(255 * fade))
        surface.blit(self._vignette, (0, 0))

        self._draw_banner(surface, age, is_tie)
        self._draw_title(surface, age, is_tie)
        self._draw_winners(surface, age, winners, winner_characters)
        self._draw_stats(surface, age, duration_seconds, enemies_defeated)
        self._draw_scoreboard(surface, age, winners, player_characters, wins)
        self._draw_prompts(surface, age)

    # ---- pieces ----------------------------------------------------------
    @staticmethod
    def _make_vignette():
        small_width, small_height = 64, 40
        small = pygame.Surface((small_width, small_height), pygame.SRCALPHA)
        for x in range(small_width):
            for y in range(small_height):
                dx, dy = (x / (small_width - 1) - 0.5) * 2, (y / (small_height - 1) - 0.5) * 2
                distance = min(1.0, math.hypot(dx, dy) / 1.25)
                small.set_at((x, y), (0, 0, 0, int(20 + 170 * distance ** 2.2)))
        return pygame.transform.smoothscale(small, (SCREEN_WIDTH, SCREEN_HEIGHT))

    def _draw_banner(self, surface, age, is_tie):
        height = int(BAND_HEIGHT * _ease_out_cubic(_clamp01(age / 0.35)))
        if height < 2:
            return
        band = pygame.Surface((SCREEN_WIDTH, height), pygame.SRCALPHA)
        band.fill((8, 8, 14, 215))
        surface.blit(band, (0, BAND_CENTER_Y - height // 2))
        line_color = TIE_COLOR if is_tie else GOLD
        for y in (BAND_CENTER_Y - height // 2, BAND_CENTER_Y + height // 2 - 3):
            pygame.draw.rect(surface, line_color, (0, y, SCREEN_WIDTH, 3))

    def _title_surface(self, text, color, outline):
        key = (text, color)
        if key not in self._title_cache:
            base = self.big_font.render(text, True, color)
            edge = self.big_font.render(text, True, outline)
            shadow = self.big_font.render(text, True, (0, 0, 0))
            pad = 10
            composed = pygame.Surface((base.get_width() + pad * 2, base.get_height() + pad * 2), pygame.SRCALPHA)
            composed.blit(shadow, (pad + 5, pad + 6))
            for dx in (-3, 0, 3):
                for dy in (-3, 0, 3):
                    composed.blit(edge, (pad + dx, pad + dy))
            composed.blit(base, (pad, pad))
            self._title_cache[key] = composed
        return self._title_cache[key]

    def _draw_title(self, surface, age, is_tie):
        progress = _clamp01((age - 0.2) / 0.5)
        if progress <= 0:
            return
        text, color, outline = ("EMPATE", TIE_COLOR, TIE_OUTLINE) if is_tie else ("VICTORIA", GOLD, GOLD_OUTLINE)
        title = self._title_surface(text, color, outline)
        scale = max(0.05, _ease_out_back(progress))
        if abs(scale - 1) > 0.01:
            title = pygame.transform.smoothscale(
                title, (max(1, int(title.get_width() * scale)), max(1, int(title.get_height() * scale))))
        title.set_alpha(int(255 * _clamp01(progress * 2.5)))
        surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, BAND_CENTER_Y - 42)))

    def _draw_winners(self, surface, age, winners, winner_characters):
        appear = _clamp01((age - 0.3) / 0.5)
        if appear <= 0:
            return
        count = len(winners)
        size, margin = 40, 14  # margin keeps hats/antennas/horns from being cropped
        canvas = size + margin * 2
        for index, (number, character) in enumerate(zip(winners, winner_characters)):
            center_x = SCREEN_WIDTH // 2 + (index - (count - 1) / 2) * 150
            hop = abs(math.sin(age * 5 + index)) * 14 if age > 0.6 else 0
            sprite = pygame.Surface((canvas, canvas), pygame.SRCALPHA)
            draw_character(sprite, pygame.Rect(margin, margin, size, size), character, facing=Direction.DOWN, moving=True,
                           step_progress=(age * 2.5) % 1.0, step_parity=int(age * 2.5) % 2)
            scale = 3.0 * max(0.05, _ease_out_back(appear))
            sprite = pygame.transform.smoothscale(sprite, (int(canvas * scale), int(canvas * scale)))
            feet_y = BAND_CENTER_Y - BAND_HEIGHT // 2 - 8 + int(margin * 3.0)  # canvas bottom margin sits below the feet
            pool = pygame.Surface((150, 36), pygame.SRCALPHA)  # soft light pool under the winner
            pygame.draw.ellipse(pool, (*character.body_color, 70), pool.get_rect())
            surface.blit(pool, pool.get_rect(center=(center_x, feet_y + 4)))
            surface.blit(sprite, sprite.get_rect(midbottom=(center_x, feet_y - hop)))

            if count == 1:
                label = self.mid_font.render(f"JUGADOR {number}  -  {character.name.upper()}", True, character.body_color)
                self._blit_with_shadow(surface, label, label.get_rect(center=(center_x, BAND_CENTER_Y + 22)),
                                       alpha=_clamp01((age - 0.6) / 0.3))

    def _draw_stats(self, surface, age, duration_seconds, enemies_defeated):
        alpha = _clamp01((age - 0.7) / 0.3)
        if alpha <= 0:
            return
        minutes, seconds = divmod(int(duration_seconds), 60)
        text = self.body_font.render(
            f"Tiempo {minutes:02d}:{seconds:02d}     Enemigos eliminados {enemies_defeated}", True, TEXT_DIM)
        text.set_alpha(int(255 * alpha))
        surface.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, BAND_CENTER_Y + 62)))

    def _draw_scoreboard(self, surface, age, winners, player_characters, wins):
        alpha = _clamp01((age - 0.8) / 0.3)
        if alpha <= 0:
            return
        center_y = BAND_CENTER_Y + BAND_HEIGHT // 2 + 55
        label = self.small_font.render("MARCADOR", True, TEXT_DIM)
        label.set_alpha(int(255 * alpha))
        surface.blit(label, label.get_rect(center=(SCREEN_WIDTH // 2, center_y - 38)))

        for index, offset in enumerate((-95, 95)):
            number = index + 1
            character = player_characters[index]
            is_winner = number in winners
            chip = pygame.Rect(0, 0, 130, 54)
            chip.center = (SCREEN_WIDTH // 2 + offset, center_y)
            chip_surface = pygame.Surface(chip.size, pygame.SRCALPHA)
            pygame.draw.rect(chip_surface, (14, 14, 22, 235), chip_surface.get_rect(), border_radius=10)
            border = GOLD if is_winner and len(winners) == 1 else character.body_color
            pygame.draw.rect(chip_surface, border, chip_surface.get_rect(), width=3 if is_winner else 2, border_radius=10)
            chip_surface.set_alpha(int(255 * alpha))
            surface.blit(chip_surface, chip)

            tag = self.small_font.render(f"J{number}", True, character.body_color)
            score = self.mid_font.render(str(wins[index]), True, (255, 255, 255))
            tag.set_alpha(int(255 * alpha))
            score.set_alpha(int(255 * alpha))
            surface.blit(tag, tag.get_rect(midleft=(chip.left + 14, chip.centery)))
            surface.blit(score, score.get_rect(midright=(chip.right - 16, chip.centery)))

            if is_winner and len(winners) == 1 and 1.0 < age < 2.0:  # floating "+1"
                rise = (age - 1.0) * 30
                plus = self.mid_font.render("+1", True, GOLD)
                plus.set_alpha(int(255 * (1 - (age - 1.0))))
                surface.blit(plus, plus.get_rect(midbottom=(chip.centerx, chip.top - 4 - rise)))

        versus = self.mid_font.render("VS", True, TEXT_DIM)
        versus.set_alpha(int(255 * alpha))
        surface.blit(versus, versus.get_rect(center=(SCREEN_WIDTH // 2, center_y)))

    def _draw_prompts(self, surface, age):
        alpha = _clamp01((age - 1.0) / 0.4)
        if alpha <= 0:
            return
        pulse = 0.65 + 0.35 * math.sin(age * 4)
        y = SCREEN_HEIGHT - 62
        for center_x, key, text in ((SCREEN_WIDTH // 2 - 170, "R", "REVANCHA"),
                                    (SCREEN_WIDTH // 2 + 170, "C", "CAMBIAR PERSONAJES")):
            key_surface = self.mid_font.render(key, True, (20, 20, 28))
            label = self.small_font.render(text, True, (235, 235, 245))
            chip = pygame.Rect(0, 0, 34, 34)
            total_width = chip.width + 12 + label.get_width()
            chip.midleft = (center_x - total_width // 2, y)
            group = pygame.Surface((total_width + 4, 40), pygame.SRCALPHA)
            local_chip = pygame.Rect(0, 3, 34, 34)
            pygame.draw.rect(group, (225, 225, 235), local_chip, border_radius=7)
            pygame.draw.rect(group, (120, 120, 140), local_chip, width=2, border_radius=7)
            group.blit(key_surface, key_surface.get_rect(center=local_chip.center))
            group.blit(label, label.get_rect(midleft=(local_chip.right + 12, local_chip.centery)))
            group.set_alpha(int(255 * alpha * pulse))
            surface.blit(group, group.get_rect(midleft=(chip.left, y)))

    @staticmethod
    def _blit_with_shadow(surface, text, rect, alpha=1.0):
        shadow = text.copy()
        shadow.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MIN)
        for piece, offset in ((shadow, (2, 2)), (text, (0, 0))):
            piece.set_alpha(int(255 * alpha))
            surface.blit(piece, rect.move(offset))
