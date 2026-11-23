import pygame

from game import Game
from input_voice import VoiceInput
from settings import FPS, SCREEN_HEIGHT, SCREEN_WIDTH
from sounds import SoundBank


def compute_scaled_rect(logical_size, screen_size):
    logical_width, logical_height = logical_size
    screen_width, screen_height = screen_size
    scale = min(screen_width / logical_width, screen_height / logical_height)
    scaled_width = max(1, round(logical_width * scale))
    scaled_height = max(1, round(logical_height * scale))
    left_margin = (screen_width - scaled_width) // 2
    top_margin = (screen_height - scaled_height) // 2
    return left_margin, top_margin, scaled_width, scaled_height


def fit_window_size(logical_size):
    """Windowed size that fits the desktop (title bar + taskbar margin); the game surface is scaled to fit."""
    desktop_width, desktop_height = pygame.display.get_desktop_sizes()[0]
    scale = min(1.0, desktop_width * 0.95 / logical_size[0], desktop_height * 0.85 / logical_size[1])
    return round(logical_size[0] * scale), round(logical_size[1] * scale)


def main():
    pygame.init()
    logical_size = (SCREEN_WIDTH, SCREEN_HEIGHT)
    game_surface = pygame.Surface(logical_size)
    screen = pygame.display.set_mode(fit_window_size(logical_size), pygame.RESIZABLE)
    pygame.display.set_caption("Mini Bomber Friends")
    clock = pygame.time.Clock()

    is_fullscreen = False

    def toggle_fullscreen():
        nonlocal screen, is_fullscreen
        is_fullscreen = not is_fullscreen
        if is_fullscreen:
            screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            pygame.display.quit()
            pygame.display.init()
            pygame.display.set_caption("Mini Bomber Friends")
            screen = pygame.display.set_mode(fit_window_size(logical_size), pygame.RESIZABLE)

    voice_input = VoiceInput()
    sound_bank = SoundBank()
    game = Game(voice_input, sound_bank, toggle_fullscreen, lambda: is_fullscreen)

    running = True
    while running:
        elapsed_seconds = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE and not is_fullscreen:
                screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
            elif event.type == pygame.KEYDOWN and (
                event.key == pygame.K_F11 or (event.key == pygame.K_RETURN and event.mod & pygame.KMOD_ALT)
            ):
                toggle_fullscreen()
            else:
                game.handle_event(event)

        game.update(elapsed_seconds)
        game.draw(game_surface)

        screen.fill((0, 0, 0))
        shake_x, shake_y = game.effects.shake_offset() if game.effects else (0, 0)
        dest_x, dest_y, dest_width, dest_height = compute_scaled_rect(logical_size, screen.get_size())
        dest_x, dest_y = dest_x + shake_x, dest_y + shake_y
        if (dest_width, dest_height) == logical_size:
            screen.blit(game_surface, (dest_x, dest_y))
        else:
            scaled_surface = pygame.transform.smoothscale(game_surface, (dest_width, dest_height))
            screen.blit(scaled_surface, (dest_x, dest_y))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
