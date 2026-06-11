# ============================================================
# enemy.py - Enemy Classes & AI
# ============================================================
import pygame
import math
import random
from settings import *
from weapons import Bullet


# ============================================================
# Particle helpers (local to enemy module)
# ============================================================
class EnemyDeathParticle:
    def __init__(self, x, y, color):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(80, 300)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - random.uniform(0, 120)
        self.life = random.uniform(0.4, 0.9)
        self.age = 0.0
        self.r = random.randint(4, 10)
        self.color = color

    def update(self, dt):
        self.age += dt
        self.vy += PARTICLE_GRAVITY * dt * 0.6
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.96
        self.vy *= 0.96

    @property
    def alive(self): return self.age < self.life

    def draw(self, surface):
        t = self.age / self.life
        alpha = int(255 * (1 - t))
        r = max(1, int(self.r * (1 - t * 0.5)))
        s = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (r + 1, r + 1), r)
        surface.blit(s, (int(self.x) - r - 1, int(self.y) - r - 1))


class HitFlash:
    def __init__(self, x, y):
        self.x = x; self.y = y
        self.life = 0.12; self.age = 0.0

    def update(self, dt): self.age += dt

    @property
    def alive(self): return self.age < self.life

    def draw(self, surface):
        r = int(20 * (1 - self.age / self.life))
        if r < 1: return
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        alpha = int(200 * (1 - self.age / self.life))
        pygame.draw.circle(s, (255, 255, 200, alpha), (r, r), r)
        surface.blit(s, (self.x - r, self.y - r))


# ============================================================
# Base Enemy
# ============================================================
class Enemy:
    def __init__(self, x, y, enemy_type, difficulty_mult):
        self.x = float(x)
        self.y = float(y)
        cfg = ENEMY_TYPES[enemy_type]
        dm = difficulty_mult

        self.type       = enemy_type
        self.hp         = cfg["hp"]   * dm["enemy_hp"]
        self.max_hp     = self.hp
        self.speed      = cfg["speed"] * dm["enemy_speed"]
        self.damage     = cfg["damage"] * dm["enemy_dmg"]
        self.score      = cfg["score"]
        self.radius     = cfg["radius"]
        self.color      = cfg["color"]
        self.attack_range = cfg["attack_range"]
        self.attack_rate  = cfg["attack_rate"]
        self.attack_timer = random.uniform(0, 1.0 / self.attack_rate)

        self.alive      = True
        self.vx         = 0.0
        self.vy         = 0.0
        self.knockback_vx = 0.0
        self.knockback_vy = 0.0
        self.hit_flash  = 0.0         # visual flash timer
        self.wander_angle = random.uniform(0, math.tau)
        self.wander_timer = 0.0

    # ------------------------------------------------------------------
    def apply_knockback(self, kx, ky):
        self.knockback_vx += kx
        self.knockback_vy += ky

    def take_damage(self, amount, particles_list):
        self.hp -= amount
        self.hit_flash = 0.12
        particles_list.append(HitFlash(int(self.x), int(self.y)))
        if self.hp <= 0:
            self.alive = False
            # Death burst
            for _ in range(random.randint(8, 16)):
                particles_list.append(
                    EnemyDeathParticle(self.x, self.y, self.color))
            return True  # died
        return False

    # ------------------------------------------------------------------
    def _move_toward_player(self, px, py, dt):
        dx = px - self.x
        dy = py - self.y
        dist = math.hypot(dx, dy)
        if dist < 1:
            return
        nx, ny = dx / dist, dy / dist
        self.vx = nx * self.speed
        self.vy = ny * self.speed

    def _separate_from_others(self, others, dt):
        """Steer away from overlapping enemies (flocking)."""
        sx, sy = 0.0, 0.0
        for o in others:
            if o is self:
                continue
            dx = self.x - o.x
            dy = self.y - o.y
            d = math.hypot(dx, dy)
            if 0 < d < (self.radius + o.radius + 4):
                sx += dx / d * 80
                sy += dy / d * 80
        self.vx += sx
        self.vy += sy

    def update(self, dt, player, all_enemies, bullets_list, particles_list):
        if not self.alive:
            return

        # Attack timer
        self.attack_timer -= dt
        self.hit_flash = max(0.0, self.hit_flash - dt)

        # Movement
        self._move_toward_player(player.x, player.y, dt)
        self._separate_from_others(all_enemies, dt)

        # Apply knockback (decays)
        self.knockback_vx *= max(0.0, 1.0 - dt * 12)
        self.knockback_vy *= max(0.0, 1.0 - dt * 12)

        self.x += (self.vx + self.knockback_vx) * dt
        self.y += (self.vy + self.knockback_vy) * dt

        # Clamp to screen
        self.x = max(self.radius, min(SCREEN_WIDTH  - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))

        # Melee attack player
        dist = math.hypot(player.x - self.x, player.y - self.y)
        if dist <= self.attack_range + player.radius and self.attack_timer <= 0:
            player.take_damage(int(self.damage), particles_list)
            self.attack_timer = 1.0 / self.attack_rate

    # ------------------------------------------------------------------
    def draw(self, surface):
        cx, cy = int(self.x), int(self.y)
        r = self.radius

        # Shadow
        shad = pygame.Surface((r * 2 + 8, r + 6), pygame.SRCALPHA)
        pygame.draw.ellipse(shad, (0, 0, 0, 50), shad.get_rect())
        surface.blit(shad, (cx - r - 4, cy + r - 3))

        # Body
        color = WHITE if self.hit_flash > 0 else self.color
        pygame.draw.circle(surface, color, (cx, cy), r)

        # Dark center
        inner_color = tuple(max(0, c - 60) for c in self.color)
        pygame.draw.circle(surface, inner_color, (cx, cy), r - 5)

        # Eyes
        eye_offset = r * 0.35
        pygame.draw.circle(surface, RED, (cx - int(eye_offset), cy - 3), 4)
        pygame.draw.circle(surface, RED, (cx + int(eye_offset), cy - 3), 4)
        pygame.draw.circle(surface, (255, 80, 80), (cx - int(eye_offset), cy - 3), 2)
        pygame.draw.circle(surface, (255, 80, 80), (cx + int(eye_offset), cy - 3), 2)

        # HP bar (only if damaged)
        if self.hp < self.max_hp:
            bar_w = r * 2 + 4
            bar_h = 5
            bx = cx - bar_w // 2
            by = cy - r - 10
            pygame.draw.rect(surface, DARK_RED, (bx, by, bar_w, bar_h))
            fill = int(bar_w * (self.hp / self.max_hp))
            pygame.draw.rect(surface, GREEN, (bx, by, fill, bar_h))
            pygame.draw.rect(surface, WHITE, (bx, by, bar_w, bar_h), 1)


# ============================================================
# Shooter Enemy (ranged)
# ============================================================
class ShooterEnemy(Enemy):
    def __init__(self, x, y, difficulty_mult):
        super().__init__(x, y, "shooter", difficulty_mult)
        cfg = ENEMY_TYPES["shooter"]
        self.bullet_speed = cfg.get("bullet_speed", 380)
        self.preferred_dist = 280   # tries to maintain this distance

    def update(self, dt, player, all_enemies, bullets_list, particles_list):
        if not self.alive:
            return

        self.attack_timer -= dt
        self.hit_flash = max(0.0, self.hit_flash - dt)

        # Movement: orbit player at preferred distance
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 1:
            nx, ny = dx / dist, dy / dist
            if dist > self.preferred_dist + 30:
                self.vx = nx * self.speed
                self.vy = ny * self.speed
            elif dist < self.preferred_dist - 30:
                self.vx = -nx * self.speed * 0.7
                self.vy = -ny * self.speed * 0.7
            else:
                # Strafe
                self.vx = ny * self.speed * 0.8
                self.vy = -nx * self.speed * 0.8

        self._separate_from_others(all_enemies, dt)

        self.knockback_vx *= max(0.0, 1.0 - dt * 12)
        self.knockback_vy *= max(0.0, 1.0 - dt * 12)
        self.x += (self.vx + self.knockback_vx) * dt
        self.y += (self.vy + self.knockback_vy) * dt
        self.x = max(self.radius, min(SCREEN_WIDTH  - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))

        # Ranged attack
        if self.attack_timer <= 0 and dist <= self.attack_range:
            angle = math.atan2(player.y - self.y, player.x - self.x)
            angle += random.uniform(-0.15, 0.15)   # slight inaccuracy
            b = Bullet(self.x, self.y, angle,
                       self.bullet_speed, int(self.damage),
                       (255, 80, 30), size=5, owner="enemy")
            bullets_list.append(b)
            self.attack_timer = 1.0 / self.attack_rate

    def draw(self, surface):
        super().draw(surface)
        # Extra antenna to distinguish shooter type
        cx, cy = int(self.x), int(self.y)
        pygame.draw.line(surface, (255, 80, 30),
                         (cx, cy - self.radius),
                         (cx, cy - self.radius - 8), 2)
        pygame.draw.circle(surface, (255, 80, 30),
                           (cx, cy - self.radius - 8), 3)


# ============================================================
# Factory
# ============================================================
def spawn_enemy(enemy_type, difficulty_mult):
    """Spawn an enemy off-screen at a random edge."""
    margin = WAVE_SPAWN_MARGIN
    side = random.randint(0, 3)
    if side == 0:   x, y = random.uniform(0, SCREEN_WIDTH), -margin
    elif side == 1: x, y = SCREEN_WIDTH + margin, random.uniform(0, SCREEN_HEIGHT)
    elif side == 2: x, y = random.uniform(0, SCREEN_WIDTH), SCREEN_HEIGHT + margin
    else:           x, y = -margin, random.uniform(0, SCREEN_HEIGHT)

    if enemy_type == "shooter":
        return ShooterEnemy(x, y, difficulty_mult)
    return Enemy(x, y, enemy_type, difficulty_mult)
