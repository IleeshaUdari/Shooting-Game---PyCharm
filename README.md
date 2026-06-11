# VOID BREACH — 2D Wave Survival Shooter

A polished, feature-rich 2D top-down shooter built with Python 3 and Pygame.

## Quick Start

```bash
# Install dependencies
pip install pygame numpy

# Run the game
cd shooter_game
python main.py
```

> `numpy` is optional — it enables procedural sound effects.
> The game runs fine without it (silent mode).

---

## Project Structure

```
shooter_game/
├── main.py          # Entry point, App state machine, sound manager
├── settings.py      # All constants, tuning values, config
├── player.py        # Player class + player-specific particles
├── enemy.py         # Enemy base class, ShooterEnemy, spawn factory
├── weapons.py       # Weapon & Bullet classes
├── game_manager.py  # Session logic, particles, pickups, screen shake
├── ui.py            # HUD, menus, buttons, sliders, overlays
└── requirements.txt
```

---

## Controls

| Key / Input         | Action                        |
|---------------------|-------------------------------|
| WASD / Arrow Keys   | Move                          |
| Left Click (hold)   | Shoot                         |
| SHIFT               | Dash (brief i-frames)         |
| R                   | Reload                        |
| 1 / 2 / 3 / 4       | Switch weapon directly        |
| Scroll Wheel        | Cycle weapons                 |
| P / ESC             | Pause                         |

---

## Weapons

| Weapon  | Damage | Fire Rate | Mag | Specialty              |
|---------|--------|-----------|-----|------------------------|
| Pistol  | 25     | 4/s       | 12  | Balanced, reliable     |
| SMG     | 14     | 12/s      | 30  | Rapid fire             |
| Shotgun | 18×7   | 1.2/s     | 6   | Devastating close range|
| Sniper  | 90     | 0.8/s     | 5   | One-shot power         |

---

## Enemy Types

| Type    | HP  | Speed | Behavior                    |
|---------|-----|-------|-----------------------------|
| Grunt   | 60  | 110   | Melee, direct pursuit       |
| Runner  | 35  | 200   | Fast melee, fragile         |
| Tank    | 220 | 65    | Heavy melee, lots of HP     |
| Shooter | 80  | 90    | Ranged, orbits at distance  |

---

## Features

- ✅ 4 distinct weapons with reload, spread, and knockback
- ✅ Dash with i-frames and cooldown indicator
- ✅ 4 enemy types with distinct AI behaviors
- ✅ Wave-based survival with scaling difficulty
- ✅ Particle effects: muzzle flash, explosions, blood, smoke, dash trails
- ✅ Screen shake on shooting and enemy death
- ✅ Floating damage numbers
- ✅ Health and ammo pickups
- ✅ Animated starfield background + CRT scanline overlay
- ✅ Custom crosshair cursor
- ✅ Full UI: Main menu, Pause, Settings, Instructions, Game Over
- ✅ Volume sliders, difficulty selection, fullscreen toggle
- ✅ Procedural SFX (no audio files needed, requires numpy)

---

## Future Enhancements

- Sprite sheets for animated characters
- Boss enemies every 5 waves
- Persistent high score leaderboard
- More weapon types (flamethrower, railgun, grenade launcher)
- Power-up system (speed boost, rapid fire, shield)
- Tilemap-based arenas with walls and cover
- Co-op local multiplayer
- Controller / gamepad support
