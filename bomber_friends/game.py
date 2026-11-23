import random
from pathlib import Path

import pygame

import input_keyboard
from arena import Arena
from bomb import Bomb
from characters import CHARACTERS
from direction import Direction
from effects import Effects
from endscreen import EndScreen
from enemy import Enemy
from explosion import Explosion
from menus import Menu, MenuScreens
from player import Player, draw_character
from powerup import BOMB as POWERUP_BOMB, FIRE as POWERUP_FIRE, SPEED as POWERUP_SPEED, PowerUp
from settings import (
    COLOR_HUD_BG,
    COLOR_TEXT,
    HUD_HEIGHT,
    POWERUP_BOMB_MAX,
    POWERUP_DROP_CHANCE,
    POWERUP_FIRE_MAX,
    POWERUP_SPEED_MAX,
    POWERUP_SPEED_STEP,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)

TITLE = "title"
CHOOSING_PLAYER_ONE_CHARACTER = "choosing_player_one_character"
CHOOSING_PLAYER_TWO_CHARACTER = "choosing_player_two_character"
PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game_over"

FONTS_DIR = Path(__file__).parent / "assets" / "fonts"


class Game:
    def __init__(self, voice_input, sound_bank, toggle_fullscreen=None, is_fullscreen=None):
        self.voice_input = voice_input
        self._toggle_fullscreen_callback = toggle_fullscreen
        self._is_fullscreen = is_fullscreen or (lambda: False)
        self.sound_bank = sound_bank
        self.font = pygame.font.Font(FONTS_DIR / "VT323-Regular.ttf", 26)
        self.title_font = pygame.font.Font(FONTS_DIR / "PressStart2P-Regular.ttf", 22)

        self.player_one_character_index = 0
        self.player_two_character_index = 1
        self.state = TITLE
        self.arena = None
        self.player_one = None
        self.player_two = None
        self.enemies = []
        self.bombs = []
        self.explosions = []
        self.powerups = []
        self.winning_player = None
        self.effects = None
        self.dead_players = set()
        self.end_screen = EndScreen()
        self.menu_screens = MenuScreens()
        self.menu_age = 0.0
        fullscreen_label = lambda: f"PANTALLA COMPLETA: {'SI' if self._is_fullscreen() else 'NO'}"
        self.title_menu = Menu([
            ("JUGAR", self._go_to_character_select),
            (fullscreen_label, self._toggle_fullscreen),
            ("SALIR", self._quit),
        ])
        self.pause_menu = Menu([
            ("CONTINUAR", self._toggle_pause),
            ("REINICIAR PARTIDA", self.reset),
            ("CAMBIAR PERSONAJES", self._go_to_character_select),
            (fullscreen_label, self._toggle_fullscreen),
            ("MENU PRINCIPAL", self._go_to_title),
        ])
        self.wins = [0, 0]
        self.match_seconds = 0.0
        self.game_over_age = 0.0
        self.enemies_defeated = 0

    def start_game(self):
        self.arena = Arena()
        self.effects = Effects(self.arena)
        self.dead_players = set()
        self.match_seconds = 0.0
        self.game_over_age = 0.0
        self.enemies_defeated = 0

        player_one_character = CHARACTERS[self.player_one_character_index]
        player_two_character = CHARACTERS[self.player_two_character_index]
        self.player_one = Player(*self.arena.player_one_spawn, character=player_one_character)
        self.player_two = Player(*self.arena.player_two_spawn, character=player_two_character)

        self.enemies = [Enemy(col, row, index) for index, (col, row) in enumerate(self.arena.enemy_spawns)]
        self.bombs = []
        self.explosions = []
        self.powerups = []
        self.winning_player = None
        self.state = PLAYING

    def reset(self):
        self.start_game()

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return

        if self.state == TITLE:
            self._handle_menu_key(self.title_menu, event.key)
            return
        if self.state == PAUSED and event.key != pygame.K_ESCAPE:
            self._handle_menu_key(self.pause_menu, event.key)
            return

        if self.state == CHOOSING_PLAYER_ONE_CHARACTER:
            self._handle_player_one_character_choice(event)
            return
        if self.state == CHOOSING_PLAYER_TWO_CHARACTER:
            self._handle_player_two_character_choice(event)
            return

        if event.key == pygame.K_r:
            self.reset()
        elif event.key == pygame.K_c:
            self._go_to_character_select()
        elif event.key == pygame.K_ESCAPE:
            self._toggle_pause()
        elif event.key == pygame.K_SPACE and self.state == PLAYING:
            self._place_bomb(self.player_one, owner=1)
        elif event.key == pygame.K_RETURN and self.state == PLAYING:
            self._place_bomb(self.player_two, owner=2)

    def _handle_menu_key(self, menu, key):
        result = menu.handle_key(key)
        if result == "move":
            self.sound_bank.play(self.sound_bank.menu_move)
        elif result == "select":
            self.sound_bank.play(self.sound_bank.menu_select)

    def _go_to_character_select(self):
        self.wins = [0, 0]
        self.state = CHOOSING_PLAYER_ONE_CHARACTER

    def _go_to_title(self):
        self.wins = [0, 0]
        self.title_menu.selected = 0
        self.state = TITLE

    def _toggle_fullscreen(self):
        if self._toggle_fullscreen_callback:
            self._toggle_fullscreen_callback()

    @staticmethod
    def _quit():
        pygame.event.post(pygame.event.Event(pygame.QUIT))

    def _toggle_pause(self):
        if self.state == PLAYING:
            self.state = PAUSED
            self.pause_menu.selected = 0
            self.sound_bank.play(self.sound_bank.pause_in)
        elif self.state == PAUSED:
            self.state = PLAYING
            self.sound_bank.play(self.sound_bank.pause_out)

    def _handle_player_one_character_choice(self, event):
        if event.key == pygame.K_a:
            self.player_one_character_index = (self.player_one_character_index - 1) % len(CHARACTERS)
        elif event.key == pygame.K_d:
            self.player_one_character_index = (self.player_one_character_index + 1) % len(CHARACTERS)
        elif event.key == pygame.K_ESCAPE:
            self._go_to_title()
        elif event.key == pygame.K_SPACE:
            if self.player_two_character_index == self.player_one_character_index:
                self.player_two_character_index = self._next_index_not_taken_by_player_one(
                    self.player_two_character_index, step=1,
                )
            self.state = CHOOSING_PLAYER_TWO_CHARACTER

    def _handle_player_two_character_choice(self, event):
        if event.key == pygame.K_LEFT:
            self.player_two_character_index = self._next_index_not_taken_by_player_one(
                self.player_two_character_index, step=-1,
            )
        elif event.key == pygame.K_RIGHT:
            self.player_two_character_index = self._next_index_not_taken_by_player_one(
                self.player_two_character_index, step=1,
            )
        elif event.key == pygame.K_RETURN:
            self.start_game()

    def _next_index_not_taken_by_player_one(self, current_index, step):
        candidate_index = current_index
        for _ in range(len(CHARACTERS)):
            candidate_index = (candidate_index + step) % len(CHARACTERS)
            if candidate_index != self.player_one_character_index:
                return candidate_index
        return current_index

    def _move_player_with_footsteps(self, player, direction, elapsed_seconds, bomb_cells):
        was_moving = player.is_moving
        player.move(direction, elapsed_seconds, self.arena, bomb_cells)
        if not was_moving and player.is_moving:
            self.sound_bank.play(self.sound_bank.footstep)

    def _place_bomb(self, player, owner):
        active_bombs_for_owner = sum(1 for bomb in self.bombs if bomb.owner == owner)
        if active_bombs_for_owner >= player.max_bombs:
            return
        col, row = player.get_cell()
        cell_already_has_a_bomb = any(bomb.col == col and bomb.row == row for bomb in self.bombs)
        if not cell_already_has_a_bomb:
            self.bombs.append(Bomb(col, row, player.explosion_range, owner=owner))
            self.sound_bank.play(self.sound_bank.bomb_place)

    def update(self, elapsed_seconds):
        self.menu_age += elapsed_seconds
        self.sound_bank.update_music(elapsed_seconds, ducked=self.state in (PAUSED, GAME_OVER))
        if self.effects is not None and self.state != PAUSED:
            self.effects.update(elapsed_seconds)
        if self.state == GAME_OVER:
            self.game_over_age += elapsed_seconds
        if self.state != PLAYING:
            return
        self.match_seconds += elapsed_seconds

        bomb_cells = {(bomb.col, bomb.row) for bomb in self.bombs}

        player_one_direction = input_keyboard.get_player_one_direction()
        if player_one_direction is None and self.voice_input is not None:
            player_one_direction = self.voice_input.get_direction()
        self._move_player_with_footsteps(self.player_one, player_one_direction, elapsed_seconds, bomb_cells)

        player_two_direction = input_keyboard.get_player_two_direction()
        self._move_player_with_footsteps(self.player_two, player_two_direction, elapsed_seconds, bomb_cells)

        if self.voice_input is not None and self.voice_input.consume_bomb_action():
            self._place_bomb(self.player_one, owner=1)

        for enemy in self.enemies:
            enemy.update(elapsed_seconds, self.arena, bomb_cells)
        for powerup in self.powerups:
            powerup.update(elapsed_seconds)

        self._check_powerup_pickup()
        self._update_bombs(elapsed_seconds)
        self._update_explosions(elapsed_seconds)
        self._check_game_over()

    def _update_bombs(self, elapsed_seconds):
        bombs_still_ticking = []
        for bomb in self.bombs:
            if bomb.update(elapsed_seconds):
                explosion = Explosion(bomb.col, bomb.row, self.arena, bomb.explosion_range)
                self.explosions.append(explosion)
                self.sound_bank.play(self.sound_bank.bomb_explode)
                self._apply_explosion_effects(explosion)
            else:
                bombs_still_ticking.append(bomb)
        self.bombs = bombs_still_ticking

    def _apply_explosion_effects(self, explosion):
        killed_enemies = [enemy for enemy in self.enemies if explosion.hits(enemy)]
        self.enemies = [enemy for enemy in self.enemies if enemy not in killed_enemies]
        for enemy in killed_enemies:
            self.effects.kill_burst(*enemy.get_rect().center)
        self.enemies_defeated += len(killed_enemies)
        if killed_enemies:
            self.sound_bank.play(self.sound_bank.enemy_death)
        self.effects.explosion(explosion)
        for cell in explosion.destroyed_cells:
            self.effects.debris(*cell)
            self._maybe_spawn_powerup(cell)

    def _maybe_spawn_powerup(self, cell):
        col, row = cell
        if random.random() >= POWERUP_DROP_CHANCE:
            return
        kind = random.choice((POWERUP_BOMB, POWERUP_FIRE, POWERUP_SPEED))
        self.powerups.append(PowerUp(col, row, kind))

    def _check_powerup_pickup(self):
        for player in (self.player_one, self.player_two):
            if player.is_moving:
                continue
            player_cell = player.get_cell()
            for powerup in self.powerups:
                if (powerup.col, powerup.row) == player_cell:
                    self._apply_powerup(player, powerup.kind)
                    self.powerups.remove(powerup)
                    self.sound_bank.play(self.sound_bank.powerup)
                    break

    def _apply_powerup(self, player, kind):
        if kind == POWERUP_BOMB:
            player.max_bombs = min(player.max_bombs + 1, POWERUP_BOMB_MAX)
        elif kind == POWERUP_FIRE:
            player.explosion_range = min(player.explosion_range + 1, POWERUP_FIRE_MAX)
        elif kind == POWERUP_SPEED:
            player.speed = min(player.speed + POWERUP_SPEED_STEP, POWERUP_SPEED_MAX)

    def _update_explosions(self, elapsed_seconds):
        self.explosions = [
            explosion for explosion in self.explosions if not explosion.update(elapsed_seconds)
        ]

    def _is_player_hit(self, player):
        for explosion in self.explosions:
            if explosion.hits(player):
                return True
        player_cells = player.get_occupied_cells()
        for enemy in self.enemies:
            if enemy.get_occupied_cells() & player_cells:
                return True
        return False

    def _check_game_over(self):
        player_one_was_hit = self._is_player_hit(self.player_one)
        player_two_was_hit = self._is_player_hit(self.player_two)

        if not player_one_was_hit and not player_two_was_hit:
            return

        for player, was_hit in ((self.player_one, player_one_was_hit), (self.player_two, player_two_was_hit)):
            if was_hit:
                self.dead_players.add(player)
                self.effects.kill_burst(*player.get_rect().center, scale=1.4)
        self.state = GAME_OVER
        self.sound_bank.play(self.sound_bank.player_death)
        self.sound_bank.play(self.sound_bank.round_over)
        if player_one_was_hit and player_two_was_hit:
            self.winning_player = None
        elif player_one_was_hit:
            self.winning_player = 2
        else:
            self.winning_player = 1
        if self.winning_player is not None:
            self.wins[self.winning_player - 1] += 1

    def draw(self, surface):
        surface.fill((0, 0, 0))

        if self.state == TITLE:
            self.menu_screens.draw_title(surface, self.menu_age, self.title_menu)
            return

        if self.state in (CHOOSING_PLAYER_ONE_CHARACTER, CHOOSING_PLAYER_TWO_CHARACTER):
            self._draw_character_select(surface)
            return

        self.arena.draw(surface, y_offset=HUD_HEIGHT)
        self.effects.draw_decals(surface, y_offset=HUD_HEIGHT)

        for powerup in self.powerups:
            powerup.draw(surface, y_offset=HUD_HEIGHT)
        for bomb in self.bombs:
            bomb.draw(surface, y_offset=HUD_HEIGHT)
        for explosion in self.explosions:
            explosion.draw(surface, y_offset=HUD_HEIGHT)
        for enemy in self.enemies:
            enemy.draw(surface, y_offset=HUD_HEIGHT)

        for player in (self.player_one, self.player_two):
            if player not in self.dead_players:
                player.draw(surface, y_offset=HUD_HEIGHT)
        self.effects.draw_particles(surface, y_offset=HUD_HEIGHT)
        self._draw_hud(surface)

        if self.state == GAME_OVER:
            self._draw_game_over_overlay(surface)
        elif self.state == PAUSED:
            self.menu_screens.draw_pause(surface, self.menu_age, self.pause_menu)

    def _draw_game_over_overlay(self, surface):
        winners = [1, 2] if self.winning_player is None else [self.winning_player]
        self.end_screen.draw(
            surface, self.game_over_age, winners, (self.player_one.character, self.player_two.character),
            self.wins, self.match_seconds, self.enemies_defeated,
        )

    def _draw_hud(self, surface):
        pygame.draw.rect(surface, COLOR_HUD_BG, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))

        row_one_top = 4
        row_one_bottom = row_one_top + self.font.get_height()
        divider_y = row_one_bottom + 4
        row_two_center_y = divider_y + (HUD_HEIGHT - divider_y) // 2
        pygame.draw.line(surface, (60, 60, 60), (0, divider_y), (SCREEN_WIDTH, divider_y), 1)

        player_one_text = (
            f"J1   bombas {self.player_one.max_bombs}   alcance {self.player_one.explosion_range}"
        )
        player_two_text = (
            f"J2   bombas {self.player_two.max_bombs}   alcance {self.player_two.explosion_range}"
        )

        player_one_label = self.font.render(player_one_text, True, self.player_one.character.body_color)
        player_two_label = self.font.render(player_two_text, True, self.player_two.character.body_color)

        surface.blit(player_one_label, (10, row_one_top))
        surface.blit(player_two_label, player_two_label.get_rect(topright=(SCREEN_WIDTH - 10, row_one_top)))

        voice_available = bool(self.voice_input and self.voice_input.available)
        voice_status = f"Voz {self.voice_input.queue_length()}/10" if voice_available else "Voz OFF"
        shared_text = f"Enemigos: {len(self.enemies)}   |   {voice_status}   |   ESC pausa   R reinicia"
        shared_label = self.font.render(shared_text, True, (190, 190, 190))
        surface.blit(shared_label, shared_label.get_rect(center=(SCREEN_WIDTH // 2, row_two_center_y)))

    def _draw_character_select(self, surface):
        self.menu_screens.draw_background(surface, self.menu_age)

        is_player_one_turn = self.state == CHOOSING_PLAYER_ONE_CHARACTER
        highlighted_index = self.player_one_character_index if is_player_one_turn else self.player_two_character_index
        index_taken_by_other_player = None if is_player_one_turn else self.player_one_character_index
        selection_ring_color = (255, 255, 255) if is_player_one_turn else (255, 210, 90)

        title_text = "Elige el personaje del Jugador 1" if is_player_one_turn else "Elige el personaje del Jugador 2"
        title = self.title_font.render(title_text, True, COLOR_TEXT)
        surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 55)))

        horizontal_spacing = 120
        row_start_x = SCREEN_WIDTH // 2 - horizontal_spacing * (len(CHARACTERS) - 1) // 2
        row_y = SCREEN_HEIGHT // 2 - 30

        for index, character in enumerate(CHARACTERS):
            portrait_center_x = row_start_x + index * horizontal_spacing
            is_selected = index == highlighted_index
            is_taken_by_other_player = index == index_taken_by_other_player
            portrait_size = 64 if is_selected else 48
            portrait_rect = pygame.Rect(0, 0, portrait_size, portrait_size)
            portrait_rect.center = (portrait_center_x, row_y)

            if is_selected:
                selection_ring = portrait_rect.inflate(16, 16)
                pygame.draw.ellipse(surface, selection_ring_color, selection_ring, 3)

            draw_character(surface, portrait_rect, character, facing=Direction.DOWN)

            if is_taken_by_other_player:
                dimming_overlay = pygame.Surface((portrait_size, portrait_size), pygame.SRCALPHA)
                dimming_overlay.fill((20, 20, 25, 150))
                surface.blit(dimming_overlay, portrait_rect.topleft)
                name_color, name_suffix = (150, 150, 150), " (J1)"
            elif is_selected:
                name_color, name_suffix = COLOR_TEXT, ""
            else:
                name_color, name_suffix = (150, 150, 150), ""

            name_label = self.font.render(character.name + name_suffix, True, name_color)
            surface.blit(name_label, name_label.get_rect(center=(portrait_center_x, row_y + portrait_size // 2 + 26)))
