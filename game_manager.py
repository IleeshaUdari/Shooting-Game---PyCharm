# ============================================================
# game_manager.py - Core Gameplay, Particles, Pickups
# ============================================================
import pygame
import math
import random
import time
from settings import *
from player import Player
from enemy import spawn_enemy
from weapons import Bullet
from ui import HUD


# ============================================================
# General Particle
# ============================================================
class Particle:
    def __init__(self, x, y, color, speed=None, angle=None,
                 size=None, lifetime=None, gravity=True):
        self.x = float(x)
        self.y = float(y)
        angle  = angle  if angle  is not None else random.uniform(0, math.tau)
        speed  = speed  if speed  is not None else random.uniform(40, 200)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color   = color
        self.r       = size     if size     is not None else random.randint(2, 6)
        self.life    = lifetime if lifetime is not None else PARTICLE_LIFETIME
        self.age     = 0.0
        self.gravity = gravity

    def update(self, dt):
        self.age += dt
        if self.gravity:
            self.vy += PARTICLE_GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.95
        self.vy *= 0.95

    @property
    def alive(self): return self.age < self.life

    def draw(self, surface):
        t = self.age / self.life
        alpha = int(255 * (1 - t))
        r = max(1, int(self.r * (1 - t * 0.4)))
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (r, r), r)
        surface.blit(s, (int(self.x) - r, int(self.y) - r))


# ============================================================
# Explosion
# ============================================================
def spawn_explosion(x, y, particles, color=(255, 140, 30), count=20, size_range=(3, 10)):
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(60, 350)
        size  = random.randint(*size_range)
        lt    = random.uniform(0.3, 0.8)
        particles.append(Particle(x, y, color, speed, angle, size, lt))
    # Smoke
    for _ in range(count // 2):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(20, 80)
        particles.append(Particle(x, y, (80, 80, 80), speed, angle,
                                  size=random.randint(5, 12),
                                  lifetime=random.uniform(0.5, 1.0), gravity=False))


# ============================================================
# Screen Shake
# ============================================================
class ScreenShake:
    def __init__(self):
        self.trauma = 0.0

    def add(self, amount):
        self.trauma = min(1.0, self.trauma + amount)

    def update(self, dt):
        self.trauma = max(0.0, self.trauma - SHAKE_DECAY * dt)

    def get_offset(self):
        if self.trauma <= 0:
            return (0, 0)
        shake = self.trauma ** 2
        ox = random.uniform(-1, 1) * MAX_SHAKE * shake
        oy = random.uniform(-1, 1) * MAX_SHAKE * shake
        return (int(ox), int(oy))


# ============================================================
# Pickup
# ============================================================
class Pickup:
    def __init__(self, x, y, kind):
        self.x = float(x)
        self.y = float(y)
        self.kind = kind   # "health" or "ammo"
        self.radius = PICKUP_RADIUS
        self.age = 0.0
        self.lifetime = PICKUP_LIFETIME
        self.alive = True
        self.bob = 0.0

    def update(self, dt):
        self.age += dt
        self.bob += dt * 3
        if self.age >= self.lifetime:
            self.alive = False

    def try_collect(self, player, particles):
        dist = math.hypot(player.x - self.x, player.y - self.y)
        if dist <= player.radius + self.radius:
            if self.kind == "health":
                player.heal(HEALTH_PICKUP_AMOUNT)
            else:
                player.add_ammo()
            self.alive = False
            for _ in range(8):
                particles.append(Particle(self.x, self.y,
                    GREEN if self.kind == "health" else CYAN,
                    speed=random.uniform(40, 120),
                    lifetime=0.4, gravity=False))
            return True
        return False

    def draw(self, surface):
        cx = int(self.x)
        cy = int(self.y + math.sin(self.bob) * 4)
        r = self.radius
        color = GREEN if self.kind == "health" else CYAN
        # Fading out near end
        alpha_ratio = min(1.0, (self.lifetime - self.age) / 2.0)
        alpha = int(255 * alpha_ratio)

        glow = pygame.Surface((r * 3, r * 3), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*color, alpha // 3), (r + r // 2, r + r // 2), r + r // 2)
        surface.blit(glow, (cx - r - r // 2, cy - r - r // 2))

        pygame.draw.circle(surface, DARK_GRAY, (cx, cy), r)
        pygame.draw.circle(surface, color, (cx, cy), r - 3)
        if self.kind == "health":
            # Cross
            pygame.draw.rect(surface, WHITE, (cx - 1, cy - 5, 3, 10))
            pygame.draw.rect(surface, WHITE, (cx - 5, cy - 1, 10, 3))
        else:
            # Bullet icon
            pygame.draw.rect(surface, WHITE, (cx - 2, cy - 5, 4, 10))
            pygame.draw.circle(surface, WHITE, (cx, cy - 5), 2)


# ============================================================
# Background Grid
# ============================================================
def draw_bg_grid(surface, camera_offset=(0, 0)):
    ox, oy = camera_offset
    grid_size = 64
    grid_color = (22, 26, 40)
    for x in range(-grid_size, SCREEN_WIDTH + grid_size, grid_size):
        xi = x + (ox % grid_size)
        pygame.draw.line(surface, grid_color, (xi, 0), (xi, SCREEN_HEIGHT))
    for y in range(-grid_size, SCREEN_HEIGHT + grid_size, grid_size):
        yi = y + (oy % grid_size)
        pygame.draw.line(surface, grid_color, (0, yi), (SCREEN_WIDTH, yi))


# ============================================================
# Floating Damage Number
# ============================================================
class DamageNumber:
    def __init__(self, x, y, amount, color=WHITE):
        self.x = float(x)
        self.y = float(y)
        self.vy = -80
        self.amount = amount
        self.color = color
        self.life = 0.8
        self.age = 0.0
        self.font = pygame.font.SysFont("consolas", 18, bold=True)

    def update(self, dt):
        self.age += dt
        self.y += self.vy * dt
        self.vy += 40 * dt

    @property
    def alive(self): return self.age < self.life

    def draw(self, surface):
        alpha = int(255 * (1 - self.age / self.life))
        surf = self.font.render(str(self.amount), True, self.color)
        surf.set_alpha(alpha)
        surface.blit(surf, (int(self.x) - surf.get_width() // 2, int(self.y)))


# ============================================================
# Wave composition
# ============================================================
WAVE_COMPOSITIONS = [
    {"grunt": 6},
    {"grunt": 4, "runner": 3},
    {"grunt": 5, "runner": 3, "shooter": 1},
    {"grunt": 4, "runner": 4, "tank": 1},
    {"grunt": 6, "runner": 4, "shooter": 2, "tank": 1},
    {"grunt": 5, "runner": 5, "shooter": 3, "tank": 2},
]

def get_wave_composition(wave_number):
    """Build an enemy type list for the given wave."""
    idx = min(wave_number - 1, len(WAVE_COMPOSITIONS) - 1)
    base = dict(WAVE_COMPOSITIONS[idx])
    # Scale counts for later waves
    if wave_number > len(WAVE_COMPOSITIONS):
        extra = wave_number - len(WAVE_COMPOSITIONS)
        for k in base:
            base[k] += int(extra * WAVE_ENEMY_SCALE * 0.5)
    # Flatten to list
    enemy_list = []
    for kind, count in base.items():
        enemy_list.extend([kind] * count)
    random.shuffle(enemy_list)
    return enemy_list


# ============================================================
# GameManager
# ============================================================
class GameManager:
    """Orchestrates the active gameplay session."""

    def __init__(self, difficulty="normal"):
        self.difficulty     = difficulty
        self.diff_mult      = DIFFICULTY[difficulty]

        self.player         = Player()
        self.enemies        = []
        self.player_bullets = []
        self.enemy_bullets  = []
        self.particles      = []
        self.pickups        = []
        self.damage_numbers = []

        self.hud            = HUD()
        self.shake          = ScreenShake()

        # Wave state
        self.wave           = 0
        self.wave_timer     = 0.0          # countdown between waves
        self.pending_spawns = []           # enemy types yet to be spawned
        self.spawn_timer    = 0.0
        self.spawn_interval = 0.6
        self.active_wave    = False

        self.time_survived  = 0.0
        self.running        = True

        self._start_wave_break()

    # ------------------------------------------------------------------
    def _start_wave_break(self):
        self.active_wave = False
        self.wave_timer  = WAVE_BREAK_TIME
        self.wave += 1

    def _start_wave(self):
        self.active_wave    = True
        self.pending_spawns = get_wave_composition(self.wave)
        self.spawn_timer    = 0.0

    # ------------------------------------------------------------------
    def update(self, dt, keys, mouse_pos, mouse_held):
        if not self.player.alive:
            self.running = False
            return

        self.time_survived += dt
        self.hud.update(dt)
        self.shake.update(dt)

        # --- Wave timer ---
        if not self.active_wave:
            self.wave_timer -= dt
            if self.wave_timer <= 0:
                self._start_wave()
        else:
            # Spawn pending enemies
            if self.pending_spawns:
                self.spawn_timer -= dt
                if self.spawn_timer <= 0:
                    kind = self.pending_spawns.pop(0)
                    self.enemies.append(spawn_enemy(kind, self.diff_mult))
                    self.spawn_timer = self.spawn_interval
            elif not self.enemies:
                # Wave cleared
                self._start_wave_break()

        # --- Player ---
        self.player.update(dt, keys, mouse_pos,
                           self.player_bullets, self.particles)

        # Shooting
        if mouse_held:
            new_b = self.player.try_shoot(self.particles)
            if new_b:
                self.player_bullets.extend(new_b)
                self.shake.add(0.04)

        # --- Enemy bullets collision with player ---
        for b in self.enemy_bullets:
            b.update(dt)
            if not b.alive:
                continue
            dist = math.hypot(self.player.x - b.x, self.player.y - b.y)
            if dist <= self.player.radius + b.size:
                self.player.take_damage(b.damage, self.particles)
                b.alive = False
                self.shake.add(0.2)

        # --- Player bullets vs enemies ---
        for b in self.player_bullets:
            b.update(dt)
            if not b.alive:
                continue
            for e in self.enemies:
                if not e.alive:
                    continue
                dist = math.hypot(e.x - b.x, e.y - b.y)
                if dist <= e.radius + b.size:
                    # Knockback direction
                    angle = math.atan2(e.y - b.y, e.x - b.x)
                    w = self.player.current_weapon
                    kb = w.knockback if hasattr(w, 'knockback') else 80
                    kx = math.cos(angle) * kb
                    ky = math.sin(angle) * kb
                    e.apply_knockback(kx, ky)

                    died = e.take_damage(b.damage, self.particles)
                    self.damage_numbers.append(
                        DamageNumber(e.x, e.y - e.radius, b.damage, YELLOW))
                    b.alive = False

                    if died:
                        self.player.score += int(e.score * self.diff_mult["score"])
                        self.player.kills += 1
                        self.shake.add(0.08)
                        spawn_explosion(e.x, e.y, self.particles,
                                        color=e.color, count=12)
                        # Chance to drop pickup
                        if random.random() < 0.18:
                            kind = random.choice(["health", "ammo"])
                            self.pickups.append(Pickup(e.x, e.y, kind))
                    break

        # --- Enemy update ---
        alive_enemies = []
        for e in self.enemies:
            e.update(dt, self.player, self.enemies,
                     self.enemy_bullets, self.particles)
            if e.alive:
                alive_enemies.append(e)
        self.enemies = alive_enemies

        # --- Pickups ---
        alive_pickups = []
        for p in self.pickups:
            p.update(dt)
            if p.alive:
                p.try_collect(self.player, self.particles)
                if p.alive:
                    alive_pickups.append(p)
        self.pickups = alive_pickups

        # --- Cleanup particles and bullets ---
        self.particles      = [p for p in self.particles if p.alive]
        self.player_bullets = [b for b in self.player_bullets if b.alive]
        self.enemy_bullets  = [b for b in self.enemy_bullets  if b.alive]
        self.damage_numbers = [d for d in self.damage_numbers if d.alive]

        # Cap particles
        if len(self.particles) > MAX_PARTICLES:
            self.particles = self.particles[-MAX_PARTICLES:]

        for d in self.damage_numbers:
            d.update(dt)

    # ------------------------------------------------------------------
    def draw(self, surface):
        offset = self.shake.get_offset()

        game_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        game_surf.fill(BG_COLOR)

        draw_bg_grid(game_surf, offset)

        # Particles (behind everything)
        for p in self.particles:
            p.draw(game_surf)

        # Pickups
        for pk in self.pickups:
            pk.draw(game_surf)

        # Enemies
        for e in self.enemies:
            e.draw(game_surf)

        # Bullets
        for b in self.player_bullets + self.enemy_bullets:
            b.draw(game_surf)

        # Player
        self.player.draw(game_surf)

        # Damage numbers
        for d in self.damage_numbers:
            d.draw(game_surf)

        surface.blit(game_surf, offset)

        # HUD (no shake)
        enemies_left = len(self.enemies) + len(self.pending_spawns)
        self.hud.draw(surface, self.player,
                      self.wave, self.wave_timer if not self.active_wave else 0,
                      enemies_left)
