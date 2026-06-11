# ============================================================
# weapons.py - Bullet & Weapon Classes
# ============================================================
import pygame
import math
import random
from settings import *


class Bullet:
    """A single projectile fired by the player or an enemy."""

    def __init__(self, x, y, angle, speed, damage, color, size=5,
                 owner="player", lifetime=1.8):
        self.x = float(x)
        self.y = float(y)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = damage
        self.color = color
        self.size = size
        self.owner = owner          # "player" or "enemy"
        self.lifetime = lifetime
        self.age = 0.0
        self.alive = True
        self.trail = []             # list of (x, y) for trail effect

    def update(self, dt):
        self.age += dt
        if self.age >= self.lifetime:
            self.alive = False
            return

        # Store trail
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)

        self.x += self.vx * dt
        self.y += self.vy * dt

        # Kill if off-screen
        if (self.x < -100 or self.x > SCREEN_WIDTH + 100 or
                self.y < -100 or self.y > SCREEN_HEIGHT + 100):
            self.alive = False

    def draw(self, surface):
        if not self.alive:
            return
        # Draw fading trail
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(180 * (i / max(len(self.trail), 1)))
            r = max(1, self.size - 2)
            trail_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (*self.color, alpha), (r, r), r)
            surface.blit(trail_surf, (int(tx) - r, int(ty) - r))

        # Glow core
        glow_r = self.size + 4
        glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*self.color, 60), (glow_r, glow_r), glow_r)
        surface.blit(glow, (int(self.x) - glow_r, int(self.y) - glow_r))
        pygame.draw.circle(surface, self.color,
                           (int(self.x), int(self.y)), self.size)
        pygame.draw.circle(surface, WHITE,
                           (int(self.x), int(self.y)), max(1, self.size - 2))

    @property
    def rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size,
                           self.size * 2, self.size * 2)


class Weapon:
    """Manages weapon state: ammo, reload, firing cooldown."""

    def __init__(self, name):
        self.name = name
        cfg = WEAPONS[name]
        self.damage       = cfg["damage"]
        self.fire_rate    = cfg["fire_rate"]
        self.bullet_speed = cfg["bullet_speed"]
        self.spread       = cfg["spread"]
        self.mag_size     = cfg["mag_size"]
        self.reload_time  = cfg["reload_time"]
        self.bps          = cfg["bullets_per_shot"]
        self.color        = cfg["color"]
        self.bullet_size  = cfg["bullet_size"]
        self.knockback    = cfg["knockback"]

        self.ammo         = self.mag_size
        self.reloading    = False
        self.reload_timer = 0.0
        self.fire_timer   = 0.0          # cooldown between shots
        self.fire_interval = 1.0 / self.fire_rate

    def update(self, dt):
        self.fire_timer = max(0.0, self.fire_timer - dt)
        if self.reloading:
            self.reload_timer -= dt
            if self.reload_timer <= 0:
                self.ammo = self.mag_size
                self.reloading = False

    def start_reload(self):
        if not self.reloading and self.ammo < self.mag_size:
            self.reloading = True
            self.reload_timer = self.reload_time

    def can_fire(self):
        return (not self.reloading and
                self.ammo > 0 and
                self.fire_timer <= 0)

    def fire(self, x, y, angle):
        """Return a list of Bullet objects and consume ammo."""
        if not self.can_fire():
            return []

        self.ammo -= 1
        self.fire_timer = self.fire_interval

        bullets = []
        for _ in range(self.bps):
            spread = (random.random() - 0.5) * self.spread * 2
            b = Bullet(x, y, angle + spread,
                       self.bullet_speed, self.damage,
                       self.color, self.bullet_size)
            bullets.append(b)

        if self.ammo == 0:
            self.start_reload()

        return bullets

    @property
    def reload_progress(self):
        if not self.reloading:
            return 1.0
        return 1.0 - (self.reload_timer / self.reload_time)
