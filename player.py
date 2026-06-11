# ============================================================
# player.py - Player Class
# ============================================================
import pygame
import math
import random
from settings import *
from weapons import Weapon


class Player:
    """Player character with movement, dash, shooting, and health."""

    WEAPON_ORDER = ["pistol", "smg", "shotgun", "sniper"]

    def __init__(self):
        self.x = float(PLAYER_START_X)
        self.y = float(PLAYER_START_Y)
        self.radius = PLAYER_RADIUS
        self.hp = PLAYER_MAX_HP
        self.max_hp = PLAYER_MAX_HP

        # Weapons
        self.weapons = {name: Weapon(name) for name in self.WEAPON_ORDER}
        self.weapon_idx = 0
        self.current_weapon = self.weapons[self.WEAPON_ORDER[0]]

        # Invincibility frames after hit
        self.invincible = False
        self.inv_timer = 0.0

        # Dash
        self.dashing = False
        self.dash_timer = 0.0
        self.dash_cd_timer = 0.0
        self.dash_vx = 0.0
        self.dash_vy = 0.0

        # Visual
        self.angle = 0.0            # facing angle (toward cursor)
        self.blink = False          # for hit flash
        self.score = 0
        self.kills = 0
        self.alive = True

        # Muzzle flash timer
        self.muzzle_flash = 0.0

    # ------------------------------------------------------------------
    def switch_weapon(self, direction):
        self.weapon_idx = (self.weapon_idx + direction) % len(self.WEAPON_ORDER)
        self.current_weapon = self.weapons[self.WEAPON_ORDER[self.weapon_idx]]

    def select_weapon(self, idx):
        idx = max(0, min(idx, len(self.WEAPON_ORDER) - 1))
        self.weapon_idx = idx
        self.current_weapon = self.weapons[self.WEAPON_ORDER[self.weapon_idx]]

    # ------------------------------------------------------------------
    def update(self, dt, keys, mouse_pos, bullets_list, particles_list):
        if not self.alive:
            return

        # --- Update all weapons ---
        for w in self.weapons.values():
            w.update(dt)

        # --- Facing angle ---
        dx = mouse_pos[0] - self.x
        dy = mouse_pos[1] - self.y
        self.angle = math.atan2(dy, dx)

        # --- Invincibility ---
        if self.invincible:
            self.inv_timer -= dt
            self.blink = int(self.inv_timer * 10) % 2 == 0
            if self.inv_timer <= 0:
                self.invincible = False
                self.blink = False

        # --- Dash cooldown ---
        if self.dash_cd_timer > 0:
            self.dash_cd_timer -= dt

        # --- Dash movement ---
        if self.dashing:
            self.dash_timer -= dt
            if self.dash_timer <= 0:
                self.dashing = False
            else:
                self.x += self.dash_vx * dt
                self.y += self.dash_vy * dt
                # Spawn dash particles
                for _ in range(3):
                    particles_list.append(DashParticle(self.x, self.y))
        else:
            # --- Normal movement ---
            vx, vy = 0.0, 0.0
            if keys[pygame.K_w] or keys[pygame.K_UP]:    vy -= 1
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:  vy += 1
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:  vx -= 1
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: vx += 1

            length = math.hypot(vx, vy)
            if length > 0:
                vx /= length
                vy /= length
            self.x += vx * PLAYER_SPEED * dt
            self.y += vy * PLAYER_SPEED * dt

        # Clamp to screen
        self.x = max(self.radius, min(SCREEN_WIDTH  - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))

        # --- Muzzle flash ---
        self.muzzle_flash = max(0.0, self.muzzle_flash - dt)

        return []

    # ------------------------------------------------------------------
    def try_shoot(self, particles_list):
        """Fire current weapon; return list of new Bullet objects."""
        w = self.current_weapon
        new_bullets = w.fire(self.x, self.y, self.angle)
        if new_bullets:
            self.muzzle_flash = 0.08
            # Muzzle spark particles
            for _ in range(6):
                particles_list.append(MuzzleParticle(
                    self.x + math.cos(self.angle) * (self.radius + 4),
                    self.y + math.sin(self.angle) * (self.radius + 4),
                    self.angle, w.color))
        return new_bullets

    def try_reload(self):
        self.current_weapon.start_reload()

    def try_dash(self, keys):
        if self.dash_cd_timer > 0 or self.dashing:
            return
        vx, vy = 0.0, 0.0
        if keys[pygame.K_w] or keys[pygame.K_UP]:    vy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  vy += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  vx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: vx += 1
        # Dash in facing direction if no movement key
        if vx == 0 and vy == 0:
            vx = math.cos(self.angle)
            vy = math.sin(self.angle)
        length = math.hypot(vx, vy)
        if length > 0:
            vx /= length
            vy /= length
        self.dash_vx = vx * PLAYER_DASH_SPEED
        self.dash_vy = vy * PLAYER_DASH_SPEED
        self.dashing = True
        self.dash_timer = PLAYER_DASH_TIME
        self.dash_cd_timer = PLAYER_DASH_CD
        self.invincible = True
        self.inv_timer = PLAYER_DASH_TIME + 0.05

    # ------------------------------------------------------------------
    def take_damage(self, amount, particles_list):
        if self.invincible or not self.alive:
            return
        self.hp -= amount
        self.invincible = True
        self.inv_timer = PLAYER_INVINCIBLE_TIME
        # Blood particles
        for _ in range(12):
            particles_list.append(BloodParticle(self.x, self.y))
        if self.hp <= 0:
            self.hp = 0
            self.alive = False

    # ------------------------------------------------------------------
    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def add_ammo(self):
        self.current_weapon.ammo = self.current_weapon.mag_size
        self.current_weapon.reloading = False

    # ------------------------------------------------------------------
    def draw(self, surface):
        if not self.alive:
            return
        if self.blink:
            return  # Skip drawing = blink effect

        cx, cy = int(self.x), int(self.y)
        r = self.radius

        # Shadow
        shadow = pygame.Surface((r * 2 + 10, r * 2 + 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 60),
                            (0, r // 2, r * 2 + 10, r + 4))
        surface.blit(shadow, (cx - r - 5, cy - r // 2 + r))

        # Outer glow ring (dash ready indicator)
        dash_ready = self.dash_cd_timer <= 0
        ring_color = ACCENT if dash_ready else DARK_GRAY
        pygame.draw.circle(surface, ring_color, (cx, cy), r + 5, 2)

        # Body
        body_color = ACCENT2 if self.dashing else (80, 180, 255)
        pygame.draw.circle(surface, body_color, (cx, cy), r)
        pygame.draw.circle(surface, WHITE, (cx, cy), r - 4)
        pygame.draw.circle(surface, (50, 130, 220), (cx, cy), r - 7)

        # Barrel line
        barrel_len = r + 12
        bx = cx + int(math.cos(self.angle) * barrel_len)
        by = cy + int(math.sin(self.angle) * barrel_len)
        pygame.draw.line(surface, WHITE, (cx, cy), (bx, by), 3)

        # Muzzle flash
        if self.muzzle_flash > 0:
            flash_x = cx + int(math.cos(self.angle) * (barrel_len + 8))
            flash_y = cy + int(math.sin(self.angle) * (barrel_len + 8))
            flash_r = random.randint(6, 14)
            flash_surf = pygame.Surface((flash_r * 2, flash_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(flash_surf, (255, 240, 100, 200),
                               (flash_r, flash_r), flash_r)
            surface.blit(flash_surf, (flash_x - flash_r, flash_y - flash_r))


# ============================================================
# Particle classes (inline here for player-specific effects)
# ============================================================

class DashParticle:
    def __init__(self, x, y):
        self.x = x + random.uniform(-8, 8)
        self.y = y + random.uniform(-8, 8)
        self.vx = random.uniform(-60, 60)
        self.vy = random.uniform(-60, 60)
        self.life = random.uniform(0.15, 0.35)
        self.age = 0.0
        self.r = random.randint(3, 7)
        self.color = ACCENT

    def update(self, dt):
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt

    @property
    def alive(self): return self.age < self.life

    def draw(self, surface):
        alpha = int(255 * (1 - self.age / self.life))
        s = pygame.Surface((self.r * 2, self.r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (self.r, self.r), self.r)
        surface.blit(s, (int(self.x) - self.r, int(self.y) - self.r))


class MuzzleParticle:
    def __init__(self, x, y, base_angle, color):
        spread = random.uniform(-0.6, 0.6)
        speed = random.uniform(80, 260)
        self.x = x
        self.y = y
        self.vx = math.cos(base_angle + spread) * speed
        self.vy = math.sin(base_angle + spread) * speed
        self.life = random.uniform(0.05, 0.15)
        self.age = 0.0
        self.r = random.randint(2, 5)
        self.color = color

    def update(self, dt):
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.85
        self.vy *= 0.85

    @property
    def alive(self): return self.age < self.life

    def draw(self, surface):
        alpha = int(255 * (1 - self.age / self.life))
        s = pygame.Surface((self.r * 2, self.r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (self.r, self.r), self.r)
        surface.blit(s, (int(self.x) - self.r, int(self.y) - self.r))


class BloodParticle:
    def __init__(self, x, y):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(60, 200)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - random.uniform(0, 80)
        self.life = random.uniform(0.3, 0.7)
        self.age = 0.0
        self.r = random.randint(3, 7)

    def update(self, dt):
        self.age += dt
        self.vy += PARTICLE_GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt

    @property
    def alive(self): return self.age < self.life

    def draw(self, surface):
        alpha = int(255 * (1 - self.age / self.life))
        s = pygame.Surface((self.r * 2, self.r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (220, 30, 30, alpha), (self.r, self.r), self.r)
        surface.blit(s, (int(self.x) - self.r, int(self.y) - self.r))
