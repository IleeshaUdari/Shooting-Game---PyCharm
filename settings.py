# ============================================================
# settings.py - Global Game Configuration
# ============================================================

# --- Screen ---
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "VOID BREACH"
FULLSCREEN = False

# --- Colors ---
BLACK       = (0, 0, 0)
WHITE       = (255, 255, 255)
RED         = (220, 50, 50)
DARK_RED    = (140, 20, 20)
GREEN       = (50, 220, 80)
DARK_GREEN  = (20, 100, 30)
BLUE        = (50, 120, 220)
CYAN        = (0, 220, 220)
YELLOW      = (255, 220, 0)
ORANGE      = (255, 140, 0)
PURPLE      = (160, 50, 220)
GRAY        = (120, 120, 120)
DARK_GRAY   = (40, 40, 50)
LIGHT_GRAY  = (180, 180, 190)
BG_COLOR    = (12, 12, 20)
PANEL_COLOR = (20, 22, 35)
ACCENT      = (0, 220, 180)
ACCENT2     = (255, 80, 120)

# --- Player ---
PLAYER_SPEED       = 280        # pixels per second
PLAYER_MAX_HP      = 100
PLAYER_START_X     = SCREEN_WIDTH // 2
PLAYER_START_Y     = SCREEN_HEIGHT // 2
PLAYER_RADIUS      = 18
PLAYER_INVINCIBLE_TIME = 0.8    # seconds after being hit
PLAYER_DASH_SPEED  = 700
PLAYER_DASH_TIME   = 0.15
PLAYER_DASH_CD     = 1.0

# --- Weapons ---
WEAPONS = {
    "pistol": {
        "damage":       25,
        "fire_rate":    4.0,     # shots/sec
        "bullet_speed": 700,
        "spread":       0.04,
        "mag_size":     12,
        "reload_time":  1.2,
        "bullets_per_shot": 1,
        "color":        YELLOW,
        "bullet_size":  5,
        "knockback":    80,
    },
    "shotgun": {
        "damage":       18,
        "fire_rate":    1.2,
        "bullet_speed": 620,
        "spread":       0.22,
        "mag_size":     6,
        "reload_time":  2.0,
        "bullets_per_shot": 7,
        "color":        ORANGE,
        "bullet_size":  4,
        "knockback":    200,
    },
    "smg": {
        "damage":       14,
        "fire_rate":    12.0,
        "bullet_speed": 800,
        "spread":       0.10,
        "mag_size":     30,
        "reload_time":  1.8,
        "bullets_per_shot": 1,
        "color":        CYAN,
        "bullet_size":  4,
        "knockback":    40,
    },
    "sniper": {
        "damage":       90,
        "fire_rate":    0.8,
        "bullet_speed": 1400,
        "spread":       0.005,
        "mag_size":     5,
        "reload_time":  2.5,
        "bullets_per_shot": 1,
        "color":        (180, 80, 255),
        "bullet_size":  6,
        "knockback":    350,
    },
}

# --- Enemies ---
ENEMY_TYPES = {
    "grunt": {
        "hp":           60,
        "speed":        110,
        "damage":       12,
        "score":        10,
        "radius":       16,
        "color":        (200, 60, 60),
        "attack_range": 40,
        "attack_rate":  1.2,
    },
    "runner": {
        "hp":           35,
        "speed":        200,
        "damage":       8,
        "score":        15,
        "radius":       12,
        "color":        (255, 140, 50),
        "attack_range": 30,
        "attack_rate":  2.0,
    },
    "tank": {
        "hp":           220,
        "speed":        65,
        "damage":       28,
        "score":        40,
        "radius":       28,
        "color":        (100, 60, 200),
        "attack_range": 55,
        "attack_rate":  0.7,
    },
    "shooter": {
        "hp":           80,
        "speed":        90,
        "damage":       18,
        "score":        25,
        "radius":       14,
        "color":        (220, 50, 180),
        "attack_range": 350,
        "attack_rate":  1.5,
        "bullet_speed": 380,
    },
}

# --- Waves ---
WAVE_ENEMY_BASE    = 6
WAVE_ENEMY_SCALE   = 1.4
WAVE_BREAK_TIME    = 4.0         # seconds between waves
WAVE_SPAWN_MARGIN  = 60          # spawn outside viewport by this margin

# --- Difficulty Multipliers ---
DIFFICULTY = {
    "easy":   {"enemy_hp": 0.7, "enemy_speed": 0.85, "enemy_dmg": 0.7,  "score": 0.8},
    "normal": {"enemy_hp": 1.0, "enemy_speed": 1.0,  "enemy_dmg": 1.0,  "score": 1.0},
    "hard":   {"enemy_hp": 1.5, "enemy_speed": 1.25, "enemy_dmg": 1.4,  "score": 1.5},
}

# --- Particles ---
PARTICLE_GRAVITY    = 300
PARTICLE_LIFETIME   = 0.6
MAX_PARTICLES       = 600

# --- Screen Shake ---
SHAKE_DECAY         = 8.0
MAX_SHAKE           = 18

# --- Pickups ---
PICKUP_LIFETIME     = 8.0
PICKUP_RADIUS       = 14
HEALTH_PICKUP_AMOUNT = 25
AMMO_PICKUP_AMOUNT   = 999      # full reload

# --- Audio ---
MUSIC_VOLUME    = 0.4
SFX_VOLUME      = 0.6

# --- UI ---
HUD_MARGIN      = 18
BAR_W           = 200
BAR_H           = 18
