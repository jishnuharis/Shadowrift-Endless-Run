# 🌑 Shadowrift: Endless Run

> **⚠️ This project is currently under active development and is far from feature-complete. Many systems are placeholders, several mechanics are commented out, and significant work remains before it resembles a polished game. Expect bugs, missing content, and rapid changes.**

---

A 2D side-scrolling survival/exploration game built with Python and Pygame. The world is procedurally generated using fractal noise (OpenSimplex), meaning no two playthroughs are the same. Survive turret fire, evade slimes, collect weapons, and explore an infinite world across a living day-night cycle.

---

## Current Features (Work in Progress)

- **Infinite procedural world** — terrain generated on-the-fly using fractal noise with chunk-based loading and caching
- **Day/Night cycle** — dynamic sky colour transitions between dawn, daytime, dusk, and night with colour interpolation
- **Player movement** — running, jumping, and gravity with full tile collision
- **Inventory system** — pick up and cycle through carried items (up to 9 slots)
- **Shield** — orbits the player facing the cursor; blocks bullets and has durability
- **Dagger** — melee weapon attached to the player (attack logic pending)
- **Slime enemy** — jumps toward the player at intervals; slows movement and tints anything it overlaps
- **Turret enemy** — rotates to face the player and fires bullets; spawns randomly in the world
- **Seeking bullets** — a rare bullet variant that steers toward the player
- **Collectibles** — shield and dagger items spawn above the terrain surface
- **Debug mode** — toggled with `Shift + F3`; displays seed, coordinates, FPS, time of day, entity counts, chunk info, and inventory
- **Hitbox visualiser** — toggled with `Tab` in debug mode
- **Pause with blur** — pressing `Escape` blurs the screen and pauses the game
- **Custom cursor** — hides the system cursor and replaces it with a custom sprite
- **Resizable window** — `pygame.RESIZABLE` support
- **Fading / pop-up text** — floating damage numbers and equipment notifications

---

## Requirements

- Python 3.8+
- [pygame](https://pypi.org/project/pygame/)
- [noise](https://pypi.org/project/noise/)
- [opensimplex](https://pypi.org/project/opensimplex/)

Install all dependencies:

```bash
pip install pygame noise opensimplex
```

---

## Running the Game

```bash
python main.py
```

Window starts at **1024 × 768** and is resizable.

---

## Project Structure

```
Game1/
├── main.py           # Entry point — spawns initial entities and starts game
├── game.py           # Main game loop, event handling, rendering pipeline
├── game_classes.py   # All entity and object classes
├── world.py          # Procedural chunk generation and rendering
├── settings.py       # Constants, global state, asset loading, utility functions
├── items.py          # Item base class (placeholder / early stage)
└── assets/
    └── images/
        ├── Characters/
        │   └── Player/
        │       ├── Idle/     # 5 frames
        │       ├── Run/      # 8 frames
        │       └── Jump/     # 1 frame
        ├── Cursor/           # Custom cursor sprite
        ├── Equipments/
        │   └── Dager/        # Dagger sprite
        └── Tiles/            # bullet, dirt, grass, plant, shield, slime, turret body/head
```

---

## Controls

| Key | Action |
|-----|--------|
| `A` | Move left |
| `D` | Move right |
| `W` | Jump |
| `E` | Cycle to next inventory item |
| `M` | Unequip current item |
| `Escape` | Pause / Unpause |
| `Shift + F3` | Toggle debug mode |
| `Tab` *(debug)* | Toggle hitbox visualisation |
| `N` (hold) | Fast-forward day/night cycle |

---

## What Still Needs to Be Built

This project is early-stage. Below is a non-exhaustive list of things that are missing or incomplete:

- **No health system** — bullets display `-1HP` text but no HP value is tracked or applied
- **No game over / death screen** — the player cannot actually die
- **No main menu or title screen**
- **No save/load system** — world seed and progress are lost on exit
- **No sound or music**
- **No score or progression system**
- **Slime spawning is commented out** — only one manually placed slime exists
- **Dagger has no attack logic** — it renders but deals no damage
- **`items.py` is a bare placeholder** — the `Item` class does nothing useful yet
- **Arrow class exists but is never used**
- **Turret tile type `4` is generated** but no image/logic is mapped to it

---

## 💡 Suggested Name

**Shadowrift: Endless Run**

The name reflects the dark procedural world (`Shadowrift`), the endless horizontal exploration (`Endless Run`), and the survival tone of the game.

Other options to consider:
- *Nocterra* — from "nox" (night) + "terra" (earth), fitting the day/night + terrain themes
- *Fractal Fall* — nods to the fractal noise world generation
- *Duskwalker* — evokes the twilight atmosphere of the day/night cycle

---

## 🗺️ Suggested Features & Mechanics to Add

Here are ideas that fit naturally with what you've already built, roughly ordered from easiest to most involved:

### Near-Term (Low Effort)
- **Player HP bar** — wire up the existing `-1HP` popup to a real health value; add a HUD health bar
- **Player death & respawn** — game over screen with seed display and restart option
- **Dagger attack** — on mouse click, check for nearby enemies within melee range and damage them
- **Sound effects** — jump, land, hit, collect, death, day/night transition SFX
- **Background music** — ambient looping track that shifts between day and night variants

### Mid-Term (Medium Effort)
- **More enemy types** — flying enemies, ground-patrol soldiers, ranged archers (the `Arrow` class is already stubbed out)
- **Enemy health & death** — slimes and turrets should have HP; show a death animation or particle burst
- **Wave / day survival system** — enemies get harder each night; surviving until dawn rewards the player
- **More biomes** — desert, snow, forest; vary tile textures and sky colour based on X position or world seed range
- **Crafting system** — collect resources (wood, stone, ore) from the world and craft items at a crafting bench tile
- **Chest / loot system** — rare chests spawn in the world containing randomised gear
- **Basic HUD** — health bar, inventory slot strip, equipped item icon, day counter, current in-game time

### Long-Term (High Effort)
- **Save & load** — serialise world seed, player position, inventory, and day count to a file
- **Underground layer** — caves below the surface with different generation logic, ore veins, and underground enemies
- **Boss encounters** — a powerful boss spawns every N days; defeating it unlocks a new gear tier
- **Skill tree / levelling** — gain XP from kills; spend points on speed, max health, or damage upgrades
- **Weather system** — rain, fog, and storms that affect visibility and slow enemies or the player
- **World boundary & lore** — a hard boundary far from spawn with a narrative reason (e.g. a corrupted rift); endgame content lies beyond it
- **Multiplayer** — local co-op using two keyboard layouts or controller support via `pygame.joystick`

---

## License

No license has been specified. All rights reserved by the author unless stated otherwise.
⚠️ All assets are self-made by me and nobody else(sorry for my poor artists). No claims will be tolerated.