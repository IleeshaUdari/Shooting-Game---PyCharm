#!/usr/bin/env python3
# ============================================================
# main.py - Entry Point & Game State Machine
# ============================================================
"""
VOID BREACH  —  2D Wave Survival Shooter
Built with Python 3 + Pygame

Controls:
  WASD / Arrows  —  Move
  SHIFT          —  Dash
  Left Click     —  Shoot
  R              —  Reload
  1/2/3/4        —  Select weapon
  Scroll         —  Cycle weapons
  P / ESC        —  Pause
"""

import sys
import pygame
from settings import *
from ui import (MainMenu, SettingsMenu, InstructionsScreen,
                PauseMenu, GameOverScreen, draw_scanlines)
from game_manager import GameManager


# ============================================================
# Audio helpers (graceful fallback if mixer unavailable)
# ============================================================
def init_audio():
    try:
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        return True
    except Exception:
        return False


def generate_tone(freq, duration_ms, volume=0.3, wave="sine"):
    """Procedurally generate a simple tone as a pygame Sound."""
    try:
        import numpy as p
        sample_rate = 44100
        n = int(sample_rate * duration_ms / 1000)
        t = np.linspace(0, duration_ms / 1000, n, endpoint=False)
        if wave == "sine":
            samples = np.sin(2 * np.pi * freq * t)
        elif wave == "square":
            samples = np.sign(np.sin(2 * np.pi * freq * t))
        elif wave == "noise":
            samples = np.random.uniform(-1, 1, n)
        else:
            samples = np.sin(2 * np.pi * freq * t)

        # Fade out
        fade = np.linspace(1, 0, n) ** 0.5
        samples = (samples * fade * volume * 32767).astype(np.int16)
        stereo = np.column_stack([samples, samples])
        sound = pygame.sndarray.make_sound(stereo)
        return sound
    except ImportError:
        return None


class SoundManager:
    """Wraps all game sounds. Falls back silently if audio fails."""

    def __init__(self, has_audio):
        self.has_audio = has_audio
        self.music_vol = MUSIC_VOLUME
        self.sfx_vol   = SFX_VOLUME
        self.sounds    = {}
        if has_audio:
            self._load()

    def _load(self):
        # Generate procedural SFX (no external files needed)
        self.sounds = {
            "shoot_pistol": generate_tone(880, 60,  0.25, "square"),
            "shoot_smg":    generate_tone(1100, 40, 0.15, "square"),
            "shoot_shotgun":generate_tone(220, 120, 0.40, "noise"),
            "shoot_sniper": generate_tone(660, 80,  0.30, "square"),
            "reload":       generate_tone(440, 200, 0.20, "sine"),
            "hit_player":   generate_tone(150, 80,  0.35, "noise"),
            "enemy_die":    generate_tone(300, 100, 0.20, "noise"),
            "pickup":       generate_tone(660, 100, 0.25, "sine"),
            "dash":         generate_tone(550, 80,  0.15, "square"),
            "wave_start":   generate_tone(220, 300, 0.20, "sine"),
        }
        # Remove None entries (numpy not available)
        self.sounds = {k: v for k, v in self.sounds.items() if v is not None}

    def play(self, name):
        if self.has_audio and name in self.sounds:
            s = self.sounds[name]
            s.set_volume(self.sfx_vol)
            s.play()

    def set_music_vol(self, v):
        self.music_vol = v
        if self.has_audio:
            pygame.mixer.music.set_volume(v)

    def set_sfx_vol(self, v):
        self.sfx_vol = v


# ============================================================
# Main Application
# ============================================================
class App:
    # Game states
    STATE_MENU         = "menu"
    STATE_GAME         = "game"
    STATE_PAUSE        = "pause"
    STATE_SETTINGS     = "settings"
    STATE_INSTRUCTIONS = "instructions"
    STATE_GAMEOVER     = "gameover"

    def __init__(self):
        pygame.init()
        self.has_audio = init_audio()

        # Display
        flags = pygame.FULLSCREEN if FULLSCREEN else 0
        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT), flags)
        pygame.display.set_caption(TITLE)
        pygame.mouse.set_visible(True)
        self.clock = pygame.time.Clock()

        # Settings state
        self.difficulty  = "normal"
        self.fullscreen  = FULLSCREEN
        self.music_vol   = MUSIC_VOLUME
        self.sfx_vol     = SFX_VOLUME

        self.sound = SoundManager(self.has_audio)

        # UI screens
        self.main_menu    = MainMenu()
        self.pause_menu   = PauseMenu()
        self.gameover_scr = GameOverScreen()
        self.settings_scr = SettingsMenu(
            self.music_vol, self.sfx_vol, self.difficulty, self.fullscreen)
        self.instructions = InstructionsScreen()

        # Game
        self.gm    = None
        self.state = self.STATE_MENU

        # Settings origin (menu or pause)
        self.settings_from = self.STATE_MENU

        # Custom cursor
        pygame.mouse.set_visible(False)
        self.cursor_surf = self._make_cursor()

    # ------------------------------------------------------------------
    def _make_cursor(self):
        """Draw a custom crosshair cursor."""
        size = 30
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cx = size // 2
        gap = 5
        arm = 10
        t = 2
        color = (0, 220, 180, 220)
        # Top
        pygame.draw.line(surf, color, (cx, cx - gap - arm), (cx, cx - gap), t)
        # Bottom
        pygame.draw.line(surf, color, (cx, cx + gap), (cx, cx + gap + arm), t)
        # Left
        pygame.draw.line(surf, color, (cx - gap - arm, cx), (cx - gap, cx), t)
        # Right
        pygame.draw.line(surf, color, (cx + gap, cx), (cx + gap + arm, cx), t)
        # Center dot
        pygame.draw.circle(surf, (255, 80, 120, 200), (cx, cx), 2)
        return surf

    # ------------------------------------------------------------------
    def _apply_settings(self):
        self.sound.set_music_vol(self.settings_scr.music_slider.value)
        self.sound.set_sfx_vol(self.settings_scr.sfx_slider.value)
        self.difficulty = self.settings_scr.get_difficulty()
        # Fullscreen toggle
        if self.settings_scr.fullscreen != self.fullscreen:
            self.fullscreen = self.settings_scr.fullscreen
            flags = pygame.FULLSCREEN if self.fullscreen else 0
            self.screen = pygame.display.set_mode(
                (SCREEN_WIDTH, SCREEN_HEIGHT), flags)

    def _new_game(self):
        self.gm = GameManager(difficulty=self.difficulty)
        self.state = self.STATE_GAME
        self.sound.play("wave_start")

    # ------------------------------------------------------------------
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 0.05)   # cap at 50ms to avoid spiral of death

            # ---- Collect events ----
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    running = False

            action = self._handle_state(dt, events)
            if action == "quit":
                running = False

            # Draw cursor
            mx, my = pygame.mouse.get_pos()
            cw, ch = self.cursor_surf.get_size()
            self.screen.blit(self.cursor_surf, (mx - cw // 2, my - ch // 2))

            pygame.display.flip()

        pygame.quit()
        sys.exit()

    # ------------------------------------------------------------------
    def _handle_state(self, dt, events):
        keys = pygame.key.get_pressed()

        # ============================================================
        if self.state == self.STATE_MENU:
            self.main_menu.update(dt)
            self.main_menu.draw(self.screen)
            for ev in events:
                action = self.main_menu.handle_event(ev)
                if action == "start":
                    self._new_game()
                elif action == "settings":
                    self.settings_from = self.STATE_MENU
                    self.state = self.STATE_SETTINGS
                elif action == "help":
                    self.state = self.STATE_INSTRUCTIONS
                elif action == "quit":
                    return "quit"

        # ============================================================
        elif self.state == self.STATE_SETTINGS:
            self.settings_scr.update(dt)
            self.settings_scr.draw(self.screen)
            for ev in events:
                result = self.settings_scr.handle_event(ev)
                if result == "back":
                    self._apply_settings()
                    self.state = self.settings_from

        # ============================================================
        elif self.state == self.STATE_INSTRUCTIONS:
            self.instructions.update(dt)
            self.instructions.draw(self.screen)
            for ev in events:
                result = self.instructions.handle_event(ev)
                if result == "back":
                    self.state = self.STATE_MENU

        # ============================================================
        elif self.state == self.STATE_GAME:
            if self.gm is None:
                self.state = self.STATE_MENU
                return

            # Key input for pause and weapon switch
            for ev in events:
                if ev.type == pygame.KEYDOWN:
                    if ev.key in (pygame.K_ESCAPE, pygame.K_p):
                        self.state = self.STATE_PAUSE
                    elif ev.key == pygame.K_r:
                        self.gm.player.try_reload()
                    elif ev.key == pygame.K_1:
                        self.gm.player.select_weapon(0)
                    elif ev.key == pygame.K_2:
                        self.gm.player.select_weapon(1)
                    elif ev.key == pygame.K_3:
                        self.gm.player.select_weapon(2)
                    elif ev.key == pygame.K_4:
                        self.gm.player.select_weapon(3)
                    elif ev.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                        self.gm.player.try_dash(keys)
                        self.sound.play("dash")
                elif ev.type == pygame.MOUSEWHEEL:
                    self.gm.player.switch_weapon(ev.y)

            mouse_held = pygame.mouse.get_pressed()[0]
            mouse_pos  = pygame.mouse.get_pos()

            prev_kills = self.gm.player.kills
            prev_hp    = self.gm.player.hp

            self.gm.update(dt, keys, mouse_pos, mouse_held)
            self.gm.draw(self.screen)
            draw_scanlines(self.screen)

            # Sound triggers
            if self.gm.player.kills > prev_kills:
                self.sound.play("enemy_die")
            if self.gm.player.hp < prev_hp:
                self.sound.play("hit_player")

            if not self.gm.running:
                self.gameover_scr = GameOverScreen()
                self.state = self.STATE_GAMEOVER

        # ============================================================
        elif self.state == self.STATE_PAUSE:
            # Draw game underneath
            if self.gm:
                self.gm.draw(self.screen)
                draw_scanlines(self.screen)
            self.pause_menu.update(dt)
            self.pause_menu.draw(self.screen)
            for ev in events:
                if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_p):
                    self.state = self.STATE_GAME
                result = self.pause_menu.handle_event(ev)
                if result == "resume":
                    self.state = self.STATE_GAME
                elif result == "settings":
                    self.settings_from = self.STATE_PAUSE
                    self.state = self.STATE_SETTINGS
                elif result == "menu":
                    self.gm = None
                    self.state = self.STATE_MENU

        # ============================================================
        elif self.state == self.STATE_GAMEOVER:
            gm = self.gm
            self.gameover_scr.update(dt)
            self.gameover_scr.draw(
                self.screen,
                score=gm.player.score,
                kills=gm.player.kills,
                wave=gm.wave,
                time_survived=gm.time_survived)
            for ev in events:
                result = self.gameover_scr.handle_event(ev)
                if result == "restart":
                    self._new_game()
                elif result == "menu":
                    self.gm = None
                    self.state = self.STATE_MENU

        return None


# ============================================================
if __name__ == "__main__":
    App().run()
