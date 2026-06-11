# ============================================================
# ui.py - HUD, Menus, and Overlay Screens
# ============================================================
import pygame
import math
import random
from settings import *


# ============================================================
# Font helper (fallback-safe)
# ============================================================
def get_font(size, bold=False):
    try:
        return pygame.font.SysFont("consolas", size, bold=bold)
    except Exception:
        return pygame.font.Font(None, size)


# ============================================================
# Animated background starfield
# ============================================================
class Starfield:
    def __init__(self, n=120):
        self.stars = [self._new_star() for _ in range(n)]

    def _new_star(self):
        return {
            "x": random.uniform(0, SCREEN_WIDTH),
            "y": random.uniform(0, SCREEN_HEIGHT),
            "r": random.uniform(0.5, 2.5),
            "speed": random.uniform(10, 60),
            "alpha": random.randint(60, 200),
        }

    def update(self, dt):
        for s in self.stars:
            s["y"] += s["speed"] * dt
            if s["y"] > SCREEN_HEIGHT + 5:
                s["y"] = -5
                s["x"] = random.uniform(0, SCREEN_WIDTH)

    def draw(self, surface):
        for s in self.stars:
            r = int(s["r"])
            if r < 1: r = 1
            surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (200, 220, 255, s["alpha"]), (r, r), r)
            surface.blit(surf, (int(s["x"]) - r, int(s["y"]) - r))


# ============================================================
# Scanline overlay for CRT feel
# ============================================================
_scanline_cache = {}

def draw_scanlines(surface):
    key = surface.get_size()
    if key not in _scanline_cache:
        overlay = pygame.Surface(key, pygame.SRCALPHA)
        for y in range(0, key[1], 4):
            pygame.draw.line(overlay, (0, 0, 0, 30), (0, y), (key[0], y))
        _scanline_cache[key] = overlay
    surface.blit(_scanline_cache[key], (0, 0))


# ============================================================
# Button
# ============================================================
class Button:
    def __init__(self, rect, text, color=ACCENT, hover_color=WHITE,
                 text_color=BLACK, font_size=28):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = get_font(font_size, bold=True)
        self.hovered = False
        self.pulse = 0.0

    def update(self, dt):
        self.pulse += dt * 4
        mx, my = pygame.mouse.get_pos()
        self.hovered = self.rect.collidepoint(mx, my)

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and
                event.button == 1 and self.rect.collidepoint(event.pos))

    def draw(self, surface):
        color = self.hover_color if self.hovered else self.color
        if self.hovered:
            # Glow
            glow = pygame.Surface(
                (self.rect.w + 20, self.rect.h + 20), pygame.SRCALPHA)
            alpha = int(80 + 40 * math.sin(self.pulse))
            pygame.draw.rect(glow, (*color, alpha),
                             glow.get_rect(), border_radius=12)
            surface.blit(glow, (self.rect.x - 10, self.rect.y - 10))

        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=8)

        label = self.font.render(self.text, True, self.text_color)
        lx = self.rect.centerx - label.get_width() // 2
        ly = self.rect.centery - label.get_height() // 2
        surface.blit(label, (lx, ly))


# ============================================================
# Slider (for settings)
# ============================================================
class Slider:
    def __init__(self, rect, label, min_val=0.0, max_val=1.0, value=0.5):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.min_val = min_val
        self.max_val = max_val
        self.value = value
        self.dragging = False
        self.font = get_font(22)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        if event.type == pygame.MOUSEMOTION and self.dragging:
            rel = (event.pos[0] - self.rect.x) / self.rect.w
            self.value = max(self.min_val,
                             min(self.max_val,
                                 self.min_val + rel * (self.max_val - self.min_val)))

    def draw(self, surface):
        label_surf = self.font.render(
            f"{self.label}: {int(self.value * 100)}%", True, LIGHT_GRAY)
        surface.blit(label_surf, (self.rect.x, self.rect.y - 26))
        pygame.draw.rect(surface, DARK_GRAY, self.rect, border_radius=4)
        fill_w = int(self.rect.w * (self.value / self.max_val))
        if fill_w > 0:
            pygame.draw.rect(surface, ACCENT,
                             (self.rect.x, self.rect.y, fill_w, self.rect.h),
                             border_radius=4)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=4)
        # Handle
        hx = self.rect.x + fill_w
        pygame.draw.circle(surface, WHITE,
                           (hx, self.rect.centery), self.rect.h // 2 + 4)
        pygame.draw.circle(surface, ACCENT,
                           (hx, self.rect.centery), self.rect.h // 2 + 2)


# ============================================================
# HUD
# ============================================================
class HUD:
    def __init__(self):
        self.font_big   = get_font(32, bold=True)
        self.font_med   = get_font(22, bold=True)
        self.font_small = get_font(18)
        self.pulse      = 0.0

    def update(self, dt):
        self.pulse += dt * 3

    def draw(self, surface, player, wave, wave_timer, total_enemies_left):
        m = HUD_MARGIN
        # ---- HP Bar ----
        hp_ratio = player.hp / player.max_hp
        bar_x, bar_y = m, SCREEN_HEIGHT - m - BAR_H - 30
        # Background
        pygame.draw.rect(surface, DARK_GRAY, (bar_x, bar_y, BAR_W, BAR_H), border_radius=4)
        # Fill
        hp_color = GREEN if hp_ratio > 0.5 else YELLOW if hp_ratio > 0.25 else RED
        fill_w = int(BAR_W * hp_ratio)
        if fill_w > 0:
            pygame.draw.rect(surface, hp_color,
                             (bar_x, bar_y, fill_w, BAR_H), border_radius=4)
        pygame.draw.rect(surface, WHITE, (bar_x, bar_y, BAR_W, BAR_H), 2, border_radius=4)
        hp_label = self.font_small.render(f"HP  {player.hp}/{player.max_hp}", True, WHITE)
        surface.blit(hp_label, (bar_x, bar_y - 20))

        # ---- Ammo ----
        w = player.current_weapon
        ammo_x, ammo_y = m, SCREEN_HEIGHT - m - BAR_H - 80
        ammo_text = f"[{w.name.upper()}]  {w.ammo} / {w.mag_size}"
        if w.reloading:
            prog = w.reload_progress
            ammo_text = f"RELOADING... {int(prog * 100)}%"
            # Reload bar
            pygame.draw.rect(surface, DARK_GRAY,
                             (bar_x, ammo_y + 24, BAR_W, 6), border_radius=3)
            pygame.draw.rect(surface, ORANGE,
                             (bar_x, ammo_y + 24, int(BAR_W * prog), 6),
                             border_radius=3)
        ammo_surf = self.font_med.render(ammo_text, True, w.color)
        surface.blit(ammo_surf, (ammo_x, ammo_y))

        # ---- Weapon slots ----
        slot_x = m
        for i, wname in enumerate(player.WEAPON_ORDER):
            wobj = player.weapons[wname]
            slot_w, slot_h = 80, 36
            sx = slot_x + i * (slot_w + 6)
            sy = SCREEN_HEIGHT - m - BAR_H - 130
            bg = PANEL_COLOR
            border = ACCENT if i == player.weapon_idx else GRAY
            pygame.draw.rect(surface, bg,   (sx, sy, slot_w, slot_h), border_radius=5)
            pygame.draw.rect(surface, border, (sx, sy, slot_w, slot_h), 2, border_radius=5)
            key_surf = self.font_small.render(f"{i+1} {wname[:3].upper()}", True,
                                             WHITE if i == player.weapon_idx else GRAY)
            surface.blit(key_surf, (sx + 5, sy + 5))
            ammo_s = self.font_small.render(f"{wobj.ammo}/{wobj.mag_size}", True,
                                            wobj.color if not wobj.reloading else ORANGE)
            surface.blit(ammo_s, (sx + 5, sy + 20))

        # ---- Score ----
        score_surf = self.font_big.render(f"SCORE: {player.score}", True, ACCENT)
        surface.blit(score_surf, (SCREEN_WIDTH - score_surf.get_width() - m, m))

        # ---- Wave info ----
        wave_surf = self.font_med.render(f"WAVE {wave}", True, YELLOW)
        surface.blit(wave_surf, (SCREEN_WIDTH // 2 - wave_surf.get_width() // 2, m))
        if wave_timer > 0:
            wt_surf = self.font_small.render(
                f"Next wave in {wave_timer:.1f}s", True, LIGHT_GRAY)
            surface.blit(wt_surf, (SCREEN_WIDTH // 2 - wt_surf.get_width() // 2, m + 34))
        else:
            left_surf = self.font_small.render(
                f"Enemies: {total_enemies_left}", True, LIGHT_GRAY)
            surface.blit(left_surf, (SCREEN_WIDTH // 2 - left_surf.get_width() // 2, m + 34))

        # ---- Dash indicator ----
        dash_x = m + BAR_W + 20
        dash_y = SCREEN_HEIGHT - m - BAR_H - 14
        if player.dash_cd_timer > 0:
            prog = 1 - (player.dash_cd_timer / PLAYER_DASH_CD)
            pygame.draw.rect(surface, DARK_GRAY, (dash_x, dash_y, 80, 12), border_radius=3)
            pygame.draw.rect(surface, CYAN,
                             (dash_x, dash_y, int(80 * prog), 12), border_radius=3)
            pygame.draw.rect(surface, WHITE, (dash_x, dash_y, 80, 12), 1, border_radius=3)
            d_surf = self.font_small.render("DASH", True, GRAY)
        else:
            pygame.draw.rect(surface, ACCENT, (dash_x, dash_y, 80, 12), border_radius=3)
            d_surf = self.font_small.render("DASH", True, ACCENT)
        surface.blit(d_surf, (dash_x, dash_y - 18))


# ============================================================
# Main Menu
# ============================================================
class MainMenu:
    def __init__(self):
        self.font_title = get_font(92, bold=True)
        self.font_sub   = get_font(26)
        self.starfield  = Starfield(150)
        self.pulse      = 0.0
        bx = SCREEN_WIDTH // 2 - 120
        by_start = SCREEN_HEIGHT // 2 - 60
        self.buttons = {
            "start":    Button((bx, by_start,       240, 54), "START GAME"),
            "settings": Button((bx, by_start + 70,  240, 54), "SETTINGS",   color=DARK_GRAY, hover_color=ACCENT),
            "help":     Button((bx, by_start + 140, 240, 54), "HOW TO PLAY", color=DARK_GRAY, hover_color=ACCENT),
            "quit":     Button((bx, by_start + 210, 240, 54), "QUIT",        color=DARK_RED,  hover_color=RED),
        }

    def update(self, dt):
        self.starfield.update(dt)
        self.pulse += dt * 2
        for b in self.buttons.values():
            b.update(dt)

    def handle_event(self, event):
        for key, btn in self.buttons.items():
            if btn.is_clicked(event):
                return key
        return None

    def draw(self, surface):
        surface.fill(BG_COLOR)
        self.starfield.draw(surface)

        # Title glow
        glow_alpha = int(120 + 60 * math.sin(self.pulse))
        glow_surf = pygame.Surface((700, 120), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (*ACCENT, glow_alpha // 4), glow_surf.get_rect(),
                         border_radius=20)
        surface.blit(glow_surf, (SCREEN_WIDTH // 2 - 350,
                                 SCREEN_HEIGHT // 4 - 40))

        title = self.font_title.render("VOID BREACH", True, ACCENT)
        tx = SCREEN_WIDTH // 2 - title.get_width() // 2
        ty = SCREEN_HEIGHT // 4 - title.get_height() // 2
        surface.blit(title, (tx, ty))

        sub = self.font_sub.render("WAVE SURVIVAL  •  PYTHON + PYGAME", True, GRAY)
        surface.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, ty + 90))

        for b in self.buttons.values():
            b.draw(surface)

        draw_scanlines(surface)


# ============================================================
# Settings Menu
# ============================================================
class SettingsMenu:
    def __init__(self, music_vol, sfx_vol, difficulty, fullscreen):
        self.font_title = get_font(54, bold=True)
        self.font_label = get_font(24)
        self.starfield  = Starfield(80)

        self.music_slider = Slider(
            (SCREEN_WIDTH // 2 - 200, 220, 400, 18),
            "MUSIC VOLUME", value=music_vol)
        self.sfx_slider = Slider(
            (SCREEN_WIDTH // 2 - 200, 300, 400, 18),
            "SFX VOLUME", value=sfx_vol)

        self.difficulties = ["easy", "normal", "hard"]
        self.diff_idx = self.difficulties.index(difficulty)

        bx = SCREEN_WIDTH // 2 - 120
        self.diff_btns = {
            "easy":   Button((bx - 140, 380, 120, 44), "EASY",   color=DARK_GREEN),
            "normal": Button((bx,       380, 120, 44), "NORMAL", color=DARK_GRAY),
            "hard":   Button((bx + 140, 380, 120, 44), "HARD",   color=DARK_RED),
        }
        self.fullscreen_btn = Button(
            (SCREEN_WIDTH // 2 - 120, 450, 240, 44),
            f"FULLSCREEN: {'ON' if fullscreen else 'OFF'}", color=DARK_GRAY)
        self.back_btn = Button(
            (SCREEN_WIDTH // 2 - 100, 530, 200, 50), "BACK", color=ACCENT)

        self.fullscreen = fullscreen

    def get_difficulty(self):
        return self.difficulties[self.diff_idx]

    def update(self, dt):
        self.starfield.update(dt)
        for b in self.diff_btns.values(): b.update(dt)
        self.fullscreen_btn.update(dt)
        self.back_btn.update(dt)

    def handle_event(self, event):
        self.music_slider.handle_event(event)
        self.sfx_slider.handle_event(event)
        for key, btn in self.diff_btns.items():
            if btn.is_clicked(event):
                self.diff_idx = self.difficulties.index(key)
        if self.fullscreen_btn.is_clicked(event):
            self.fullscreen = not self.fullscreen
            self.fullscreen_btn.text = f"FULLSCREEN: {'ON' if self.fullscreen else 'OFF'}"
        if self.back_btn.is_clicked(event):
            return "back"
        return None

    def draw(self, surface):
        surface.fill(BG_COLOR)
        self.starfield.draw(surface)
        title = self.font_title.render("SETTINGS", True, ACCENT)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 80))

        self.music_slider.draw(surface)
        self.sfx_slider.draw(surface)

        # Difficulty label
        diff_label = self.font_label.render("DIFFICULTY:", True, LIGHT_GRAY)
        surface.blit(diff_label, (SCREEN_WIDTH // 2 - diff_label.get_width() // 2, 348))
        for key, btn in self.diff_btns.items():
            if key == self.get_difficulty():
                btn.color = ACCENT
            else:
                orig = {"easy": DARK_GREEN, "normal": DARK_GRAY, "hard": DARK_RED}
                btn.color = orig[key]
            btn.draw(surface)

        self.fullscreen_btn.draw(surface)
        self.back_btn.draw(surface)
        draw_scanlines(surface)


# ============================================================
# Instructions Screen
# ============================================================
class InstructionsScreen:
    def __init__(self):
        self.font_title = get_font(48, bold=True)
        self.font_h     = get_font(26, bold=True)
        self.font_body  = get_font(20)
        self.starfield  = Starfield(80)
        self.back_btn   = Button(
            (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 90, 200, 50),
            "BACK", color=ACCENT)
        self.sections = [
            ("MOVEMENT",   ["WASD / Arrow Keys  —  Move",
                            "SHIFT  —  Dash (brief invincibility)"]),
            ("COMBAT",     ["LEFT CLICK  —  Shoot",
                            "R  —  Reload",
                            "1/2/3/4  —  Switch weapon",
                            "Scroll Wheel  —  Cycle weapons"]),
            ("OBJECTIVE",  ["Survive endless waves of enemies",
                            "Collect health & ammo pickups",
                            "Score multiplies with difficulty"]),
            ("WEAPONS",    ["Pistol: balanced, fast reload",
                            "SMG: rapid fire, high spread",
                            "Shotgun: devastating close range",
                            "Sniper: one-shot power, slow fire"]),
        ]

    def update(self, dt):
        self.starfield.update(dt)
        self.back_btn.update(dt)

    def handle_event(self, event):
        if self.back_btn.is_clicked(event):
            return "back"
        return None

    def draw(self, surface):
        surface.fill(BG_COLOR)
        self.starfield.draw(surface)
        title = self.font_title.render("HOW TO PLAY", True, ACCENT)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 40))

        col_w = SCREEN_WIDTH // 2 - 40
        for ci, (heading, lines) in enumerate(self.sections):
            col = ci % 2
            row = ci // 2
            bx = 40 + col * (col_w + 40)
            by = 130 + row * 180

            # Box
            pygame.draw.rect(surface, PANEL_COLOR,
                             (bx, by, col_w, 160), border_radius=8)
            pygame.draw.rect(surface, ACCENT, (bx, by, col_w, 160), 2, border_radius=8)

            h = self.font_h.render(heading, True, ACCENT)
            surface.blit(h, (bx + 14, by + 10))
            pygame.draw.line(surface, DARK_GRAY,
                             (bx + 14, by + 40), (bx + col_w - 14, by + 40), 1)
            for li, line in enumerate(lines):
                l = self.font_body.render(line, True, LIGHT_GRAY)
                surface.blit(l, (bx + 14, by + 50 + li * 26))

        self.back_btn.draw(surface)
        draw_scanlines(surface)


# ============================================================
# Pause Menu
# ============================================================
class PauseMenu:
    def __init__(self):
        self.font_title = get_font(64, bold=True)
        bx = SCREEN_WIDTH // 2 - 130
        self.buttons = {
            "resume":   Button((bx, SCREEN_HEIGHT // 2 - 50, 260, 54), "RESUME"),
            "settings": Button((bx, SCREEN_HEIGHT // 2 + 20, 260, 54), "SETTINGS",
                               color=DARK_GRAY, hover_color=ACCENT),
            "menu":     Button((bx, SCREEN_HEIGHT // 2 + 90, 260, 54), "MAIN MENU",
                               color=DARK_RED, hover_color=RED),
        }
        self.pulse = 0.0

    def update(self, dt):
        self.pulse += dt * 2
        for b in self.buttons.values():
            b.update(dt)

    def handle_event(self, event):
        for key, btn in self.buttons.items():
            if btn.is_clicked(event):
                return key
        return None

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 10, 170))
        surface.blit(overlay, (0, 0))

        title = self.font_title.render("PAUSED", True, WHITE)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2,
                             SCREEN_HEIGHT // 2 - 140))
        for b in self.buttons.values():
            b.draw(surface)


# ============================================================
# Game Over Screen
# ============================================================
class GameOverScreen:
    def __init__(self):
        self.font_title = get_font(80, bold=True)
        self.font_stat  = get_font(28)
        self.font_sub   = get_font(22)
        self.starfield  = Starfield(100)
        bx = SCREEN_WIDTH // 2 - 130
        self.buttons = {
            "restart": Button((bx, SCREEN_HEIGHT - 200, 260, 54), "PLAY AGAIN"),
            "menu":    Button((bx, SCREEN_HEIGHT - 130, 260, 54), "MAIN MENU",
                              color=DARK_GRAY, hover_color=ACCENT),
        }

    def update(self, dt):
        self.starfield.update(dt)
        for b in self.buttons.values():
            b.update(dt)

    def handle_event(self, event):
        for key, btn in self.buttons.items():
            if btn.is_clicked(event):
                return key
        return None

    def draw(self, surface, score, kills, wave, time_survived):
        surface.fill((10, 4, 8))
        self.starfield.draw(surface)

        title = self.font_title.render("GAME OVER", True, ACCENT2)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 80))

        stats = [
            ("SCORE",        f"{score:,}"),
            ("KILLS",        f"{kills}"),
            ("WAVE REACHED", f"{wave}"),
            ("TIME SURVIVED",f"{int(time_survived // 60)}m {int(time_survived % 60)}s"),
        ]
        for i, (label, val) in enumerate(stats):
            cy = 230 + i * 60
            l_surf = self.font_stat.render(label, True, GRAY)
            v_surf = self.font_stat.render(val, True, WHITE)
            surface.blit(l_surf, (SCREEN_WIDTH // 2 - 200, cy))
            surface.blit(v_surf, (SCREEN_WIDTH // 2 + 60, cy))
            pygame.draw.line(surface, DARK_GRAY,
                             (SCREEN_WIDTH // 2 - 200, cy + 34),
                             (SCREEN_WIDTH // 2 + 200, cy + 34), 1)

        for b in self.buttons.values():
            b.draw(surface)
        draw_scanlines(surface)
