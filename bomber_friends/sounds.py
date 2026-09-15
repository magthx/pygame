import math
import random
import struct

import pygame

SAMPLE_RATE = 22050
ATTACK_SECONDS = 0.010


def _clamp_sample(value):
    return max(-32767, min(32767, int(value)))


def _attack_multiplier(progress, attack_progress):
    if attack_progress <= 0 or progress >= attack_progress:
        return 1.0
    return progress / attack_progress


def _decay_envelope(progress, curve):
    return max(0.0, 1 - progress) ** curve


def _tone_sound(frequency, duration, volume=0.3, wave="sine", decay_curve=2.0):
    sample_count = int(SAMPLE_RATE * duration)
    attack_progress = min(0.4, ATTACK_SECONDS / duration)
    samples = []
    for index in range(sample_count):
        t = index / SAMPLE_RATE
        progress = index / sample_count
        phase = 2 * math.pi * frequency * t
        raw_value = math.sin(phase) if wave == "sine" else (1.0 if math.sin(phase) >= 0 else -1.0)
        envelope = _decay_envelope(progress, decay_curve) * _attack_multiplier(progress, attack_progress)
        samples.append(_clamp_sample(raw_value * envelope * volume * 32767))
    buffer = struct.pack("<%dh" % sample_count, *samples)
    return pygame.mixer.Sound(buffer=buffer)


def _sweep_sound(start_frequency, end_frequency, duration, volume=0.3, wave="sine", decay_curve=1.4):
    sample_count = int(SAMPLE_RATE * duration)
    attack_progress = min(0.4, ATTACK_SECONDS / duration)
    samples = []
    phase = 0.0
    for index in range(sample_count):
        progress = index / sample_count
        eased_progress = 1 - (1 - progress) ** 2
        frequency = start_frequency + (end_frequency - start_frequency) * eased_progress
        phase += 2 * math.pi * frequency / SAMPLE_RATE
        raw_value = math.sin(phase) if wave == "sine" else (1.0 if math.sin(phase) >= 0 else -1.0)
        envelope = _decay_envelope(progress, decay_curve) * _attack_multiplier(progress, attack_progress)
        samples.append(_clamp_sample(raw_value * envelope * volume * 32767))
    buffer = struct.pack("<%dh" % sample_count, *samples)
    return pygame.mixer.Sound(buffer=buffer)


def _explosion_sound(duration, volume=0.45, thump_start_frequency=85, thump_end_frequency=38):
    sample_count = int(SAMPLE_RATE * duration)
    attack_progress = min(0.02, ATTACK_SECONDS / duration)
    samples = []
    thump_phase = 0.0
    smoothed_noise = 0.0
    for index in range(sample_count):
        progress = index / sample_count

        darkening = min(1.0, progress / 0.45)
        filter_openness = 0.34 - 0.29 * darkening
        raw_noise = random.uniform(-1, 1)
        smoothed_noise += (raw_noise - smoothed_noise) * filter_openness

        thump_frequency = thump_start_frequency + (thump_end_frequency - thump_start_frequency) * min(1.0, progress / 0.6)
        thump_phase += 2 * math.pi * thump_frequency / SAMPLE_RATE
        thump = math.sin(thump_phase)

        crack_envelope = math.exp(-24 * progress)
        rumble_envelope = math.exp(-2.3 * progress)
        thump_envelope = math.exp(-3.0 * progress)

        mixed = smoothed_noise * crack_envelope + smoothed_noise * rumble_envelope * 0.55 + thump * thump_envelope * 0.55
        mixed = max(-1.0, min(1.0, mixed))

        envelope = _attack_multiplier(progress, attack_progress)
        samples.append(_clamp_sample(mixed * envelope * volume * 32767))
    buffer = struct.pack("<%dh" % sample_count, *samples)
    return pygame.mixer.Sound(buffer=buffer)


class SoundBank:
    def __init__(self):
        self.enabled = False
        try:
            pygame.mixer.quit()
        except Exception:
            pass
        try:
            pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1)
        except Exception as exc:
            print(f"[sonido] deshabilitado ({exc}); el juego sigue jugable sin audio.")
            return

        try:
            self.bomb_place = _tone_sound(150, 0.12, volume=0.28, wave="sine", decay_curve=1.6)
            self.bomb_explode = _explosion_sound(0.65, volume=0.42)
            self.footstep = _tone_sound(190, 0.05, volume=0.06, wave="sine", decay_curve=2.5)
            self.powerup = _sweep_sound(520, 1050, 0.2, volume=0.22, wave="sine", decay_curve=1.2)
            self.round_over = _sweep_sound(400, 90, 0.6, volume=0.3, wave="sine", decay_curve=1.0)
            self.enabled = True
        except Exception as exc:
            print(f"[sonido] no se pudieron generar los efectos ({exc}); el juego sigue jugable sin audio.")

    def play(self, sound):
        if self.enabled and sound is not None:
            sound.play()
