import math
import random

import pygame

from settings import COLOR_BLOCK, COLOR_BLOCK_EDGE, COLS, ROWS, TILE_SIZE

ARENA_SIZE = (COLS * TILE_SIZE, ROWS * TILE_SIZE)
BLOOD_COLORS = ((165, 10, 16), (195, 18, 24), (130, 8, 14))
SHAKE_PER_EXPLOSION = 4.0
SHAKE_MAX = 7.0
SHAKE_DECAY = 9.0
SCORCH_SECONDS = 5.0  # burn marks fade out over their last 60% of life
EMBER_SECONDS = 1.5  # embers glow orange then cool down

BLOOD, DEBRIS, SMOKE, SPARK = "blood", "debris", "smoke", "spark"


class _Particle:
    __slots__ = ("kind", "x", "y", "vx", "vy", "age", "life", "color", "size", "drag")

    def __init__(self, kind, x, y, angle, speed, life, color, size, drag):
        self.kind, self.x, self.y = kind, x, y
        self.vx, self.vy = math.cos(angle) * speed, math.sin(angle) * speed
        self.age, self.life, self.color, self.size, self.drag = 0.0, life, color, size, drag


class Effects:
    """Visual polish: persistent floor decals (blood, scorch), particles and screen shake.

    All coordinates are arena pixels (no HUD offset).
    """

    def __init__(self, arena):
        self.arena = arena
        self.decals = pygame.Surface(ARENA_SIZE, pygame.SRCALPHA)
        self._layer = pygame.Surface(ARENA_SIZE, pygame.SRCALPHA)
        self.particles = []
        self.scorches = []  # [col, row, age_seconds, stain_surface]
        self.shake = 0.0

    # ---- spawning -------------------------------------------------------
    def kill_burst(self, x, y, scale=1.0):
        """Blood spray + a pool left on the floor."""
        self._blood_pool(x, y, scale)
        for _ in range(int(random.randint(18, 26) * scale)):
            self.particles.append(_Particle(
                BLOOD, x, y, random.uniform(0, math.tau), random.uniform(60, 220) * scale,
                random.uniform(0.35, 0.8), random.choice(BLOOD_COLORS), random.uniform(2, 4), 3.5,
            ))

    def explosion(self, explosion):
        self.shake = min(SHAKE_MAX, self.shake + SHAKE_PER_EXPLOSION)
        for col, row in explosion.affected_cells:
            x, y = (col + 0.5) * TILE_SIZE, (row + 0.5) * TILE_SIZE
            self._scorch(col, row)
            if random.random() < 0.35:
                self.particles.append(_Particle(
                    SMOKE, x + random.uniform(-10, 10), y + random.uniform(-10, 10), -math.pi / 2,
                    random.uniform(15, 35), random.uniform(0.9, 1.5), (55, 55, 55), random.uniform(7, 12), 1.0,
                ))
            if random.random() < 0.5:
                self.particles.append(_Particle(
                    SPARK, x, y, random.uniform(0, math.tau), random.uniform(90, 230),
                    random.uniform(0.2, 0.45), (255, random.randint(150, 220), 60), 2, 2.5,
                ))

    def debris(self, col, row):
        x, y = (col + 0.5) * TILE_SIZE, (row + 0.5) * TILE_SIZE
        for _ in range(random.randint(8, 11)):
            self.particles.append(_Particle(
                DEBRIS, x, y, random.uniform(0, math.tau), random.uniform(80, 200),
                random.uniform(0.4, 0.8), random.choice((COLOR_BLOCK, COLOR_BLOCK_EDGE)),
                random.uniform(3, 6), 3.0,
            ))

    # ---- decals ----------------------------------------------------------
    def _blood_pool(self, x, y, scale):
        for _ in range(random.randint(5, 8)):
            center = (x + random.gauss(0, 7 * scale), y + random.gauss(0, 7 * scale))
            pygame.draw.circle(self.decals, (*random.choice(BLOOD_COLORS), random.randint(190, 235)),
                               center, random.uniform(6, 13) * scale)
        pygame.draw.circle(self.decals, (170, 28, 30, 170), (x - 2, y - 2), 3 * scale)  # wet highlight
        for _ in range(random.randint(6, 10)):
            angle, dist = random.uniform(0, math.tau), random.uniform(12, 28) * scale
            pygame.draw.circle(self.decals, (*random.choice(BLOOD_COLORS), 200),
                               (x + math.cos(angle) * dist, y + math.sin(angle) * dist), random.uniform(1, 3))
        self._clear_solid_cells_near(x, y)

    def _scorch(self, col, row):
        self.scorches.append([col, row, 0.0, self._make_scorch_stain(), self._make_embers()])

    @staticmethod
    def _make_scorch_stain():
        """Soft charred patch: irregular blobs from a pale brown rim to a black core, blurred, plus soot streaks and ash."""
        size, mid = TILE_SIZE, TILE_SIZE / 2
        stain = pygame.Surface((size, size), pygame.SRCALPHA)
        blobs = [(mid + random.gauss(0, 3), mid + random.gauss(0, 3)) for _ in range(5)]
        for radius, color in ((19, (60, 45, 28, 55)), (16, (38, 28, 18, 95)), (12, (22, 17, 13, 140)), (7, (8, 6, 6, 200))):
            for bx, by in blobs:
                pygame.draw.circle(stain, color, (bx, by), radius * random.uniform(0.75, 1.0))
        stain = pygame.transform.smoothscale(pygame.transform.smoothscale(stain, (size // 3, size // 3)), (size, size))
        for _ in range(random.randint(5, 8)):  # soot streaks radiating outward
            angle, start, end = random.uniform(0, math.tau), random.uniform(5, 9), random.uniform(15, 21)
            pygame.draw.line(stain, (10, 8, 8, 70), (mid + math.cos(angle) * start, mid + math.sin(angle) * start),
                             (mid + math.cos(angle) * end, mid + math.sin(angle) * end), random.choice((1, 1, 2)))
        for _ in range(random.randint(8, 14)):  # ash flecks
            angle, dist = random.uniform(0, math.tau), random.uniform(4, 19)
            pygame.draw.circle(stain, (150, 145, 135, random.randint(60, 120)),
                               (mid + math.cos(angle) * dist, mid + math.sin(angle) * dist), 1)
        return stain

    @staticmethod
    def _make_embers():
        embers = []
        for _ in range(random.randint(4, 7)):
            angle, dist = random.uniform(0, math.tau), random.uniform(2, 14)
            embers.append((math.cos(angle) * dist, math.sin(angle) * dist, random.uniform(1.0, 2.2), random.uniform(0, math.tau)))
        return embers

    def _clear_solid_cells_near(self, x, y):
        """Keep blood off walls/blocks: erase decals on any solid cell around (x, y)."""
        for col in range(int(x // TILE_SIZE) - 1, int(x // TILE_SIZE) + 2):
            for row in range(int(y // TILE_SIZE) - 1, int(y // TILE_SIZE) + 2):
                if 0 <= col < COLS and 0 <= row < ROWS and self.arena.is_solid(col, row):
                    self.decals.fill((0, 0, 0, 0), (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))

    # ---- update / draw ---------------------------------------------------
    def update(self, elapsed_seconds):
        self.shake *= math.exp(-SHAKE_DECAY * elapsed_seconds)
        for scorch in self.scorches:
            scorch[2] += elapsed_seconds
        self.scorches = [s for s in self.scorches if s[2] < SCORCH_SECONDS]
        alive = []
        for p in self.particles:
            p.age += elapsed_seconds
            if p.age >= p.life:
                if p.kind == BLOOD and not self.arena.is_solid(int(p.x // TILE_SIZE), int(p.y // TILE_SIZE)):
                    pygame.draw.circle(self.decals, (*p.color, 190), (p.x, p.y), p.size * 0.8)
                continue
            damping = math.exp(-p.drag * elapsed_seconds)
            p.vx *= damping
            p.vy *= damping
            p.x += p.vx * elapsed_seconds
            p.y += p.vy * elapsed_seconds
            alive.append(p)
        self.particles = alive

    def shake_offset(self):
        if self.shake < 0.3:
            return 0, 0
        return round(random.uniform(-self.shake, self.shake)), round(random.uniform(-self.shake, self.shake))

    def draw_decals(self, surface, y_offset):
        for col, row, age, stain, _embers in self.scorches:
            stain.set_alpha(int(255 * min(1.0, (1 - age / SCORCH_SECONDS) / 0.6)))
            surface.blit(stain, (col * TILE_SIZE, y_offset + row * TILE_SIZE))
        surface.blit(self.decals, (0, y_offset))

    def draw_particles(self, surface, y_offset):
        if not self.particles and not self.scorches:
            return
        self._layer.fill((0, 0, 0, 0))
        for col, row, age, _stain, embers in self.scorches:
            glow = 1 - age / EMBER_SECONDS
            if glow <= 0:
                continue
            center_x, center_y = (col + 0.5) * TILE_SIZE, (row + 0.5) * TILE_SIZE
            for dx, dy, radius, flicker_phase in embers:
                flicker = 0.65 + 0.35 * math.sin(age * 28 + flicker_phase)
                alpha = int(255 * glow * flicker)
                pygame.draw.circle(self._layer, (255, 90, 20, alpha // 2), (center_x + dx, center_y + dy), radius + 1.5)
                pygame.draw.circle(self._layer, (255, 190, 80, alpha), (center_x + dx, center_y + dy), radius)
        for p in self.particles:
            t = p.age / p.life
            if p.kind == SMOKE:
                pygame.draw.circle(self._layer, (*p.color, int(110 * (1 - t))), (p.x, p.y), p.size * (1 + t))
            elif p.kind == DEBRIS:
                half = max(1, p.size * (1 - t) / 2)
                pygame.draw.rect(self._layer, (*p.color, 255), (p.x - half, p.y - half, half * 2, half * 2))
            else:
                alpha = 255 if p.kind == BLOOD else int(255 * (1 - t))
                pygame.draw.circle(self._layer, (*p.color, alpha), (p.x, p.y), p.size)
        surface.blit(self._layer, (0, y_offset))
