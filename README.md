# Roguelike Dungeon Crawler

A procedurally-generated roguelike dungeon crawler with ASCII graphics, built in Python.

## Features

- 20 procedurally-generated dungeon levels using hybrid BSP + Cellular Automata
- Turn-based tactical combat with stats (STR, DEX, CON, HP, AC)
- 8 monster types with AI pathfinding (Rat, Goblin, Orc, Skeleton, Troll, Wyvern, Demon, Dragon)
- Boss encounters on levels 5, 10, 15, and 20
- Equipment system with weapons, armor, and accessories
- Experience and leveling with stat progression (player chooses stat on level up)
- Inventory management (20 slots) with consumable items (potions, scrolls)
- Field of view with recursive shadowcasting algorithm
- SQLite-based save/load system (migrated from JSON)
- Color terminal UI with 4 panels (map, stats, inventory, message log)
- Item rarity tiers: Common, Uncommon, Rare, Epic
- Magic weapons and armor with +1 to +3 bonuses
- Difficulty settings (easy, normal, hard)

## Installation

### Requirements
- Python 3.8 or higher
- `curses` library (built-in on Unix/Mac, install `windows-curses` on Windows)

### Windows
```bash
pip install windows-curses
```

### Unix/Mac
No additional dependencies required. All modules are from the Python standard library.

## How to Play

### Starting the Game
```bash
python main.py
```

### Controls
| Key | Action |
|-----|--------|
| Arrow Keys / WASD | Move character |
| y, u, b, n | Diagonal movement |
| g | Pick up item |
| i | Open/close inventory |
| e | Equip item (in inventory) |
| u | Use consumable (in inventory) |
| d | Drop item (in inventory) |
| < / > | Use stairs (up/down) |
| . | Wait one turn |
| S | Save game |
| Q | Quit (saves first) |
| ? | Help screen |
| ESC | Close menus |

### Objective
Descend through 20 dungeon levels, defeat bosses on levels 5, 10, 15, and 20, and conquer the dungeon. Collect equipment, level up, and survive!

### Combat
- Combat is turn-based: you move, then all enemies move
- Attack by moving into an enemy (bump attack)
- Hit chance: d20 + STR modifier + weapon bonus >= target AC
- Damage: weapon dice + STR modifier (minimum 1)
- Monsters have AI states: idle (wander), alert (investigate), combat (pathfind to player)

### Character Stats
| Stat | Effect |
|------|--------|
| **STR** (Strength) | +1 melee damage per 2 STR above 10 |
| **DEX** (Dexterity) | +1 AC per 2 DEX above 10, affects hit chance |
| **CON** (Constitution) | +2 HP per CON point |
| **HP** | Hit Points - reach 0 and you die |
| **AC** | Armor Class - base 10 + DEX modifier + armor bonus |
| **Level** | Gain XP from kills, level up to increase stats |

### Leveling Up
- XP thresholds: Level N requires 100 * N * (N+1) / 2 XP
- On level up: choose +1 to STR, DEX, or CON
- HP increases by 1d8 + CON modifier
- Full HP restoration on level up

### Items
- **Weapons**: Dagger (1d4), Sword (1d6), Longsword (1d8), Greatsword (2d6)
- **Armor**: Leather (+2 AC), Chainmail (+4 AC), Plate (+6 AC)
- **Accessories**: Rings and Amulets with stat bonuses
- **Consumables**: Health Potions (2d6+2 HP), Greater Health Potions (4d6+4 HP), Scrolls of Teleport, Scrolls of Mapping
- Magic items have +1 to +3 bonuses (Uncommon/Rare/Epic)

### Monsters
| Monster | Levels | Danger |
|---------|--------|--------|
| Rat | 1-2 | Low |
| Goblin | 1-4 | Low |
| Orc | 3-8 | Medium |
| Skeleton | 4-9 | Medium |
| Troll | 7-12 | High |
| Wyvern | 10-15 | High |
| Demon | 13-18 | Very High |
| Dragon | 16-20 | Extreme |

### Boss Encounters
- **Level 5**: Goblin King
- **Level 10**: Orc Warlord
- **Level 15**: Troll Chieftain
- **Level 20**: Ancient Dragon

Bosses have 3x HP, +4 to all stats, +5 AC, double damage, and 5x XP reward.

### UI Symbols
| Symbol | Meaning |
|--------|---------|
| @ | Player (yellow) |
| # | Wall |
| . | Floor |
| < > | Stairs up/down |
| Letters | Monsters (red = normal, magenta = boss) |
| ) | Weapon (yellow) |
| [ | Armor (cyan) |
| ! | Potion (green) |
| ? | Scroll (blue) |
| = | Accessory |

## Development

### Project Structure
```
roguelike_dungeon/
├── main.py                 # Entry point, curses setup
├── game.py                 # Game class, state management
├── config.py               # Constants, settings, color definitions
├── entities/
│   ├── entity.py           # Base Entity, Position, Stats
│   ├── player.py           # Player class with inventory/equipment
│   ├── monster.py          # Monster class, AI, type definitions
│   └── item.py             # Item hierarchy (Weapon, Armor, etc.)
├── map_generation/
│   ├── tile.py             # Tile class and TileType enum
│   ├── dungeon_map.py      # DungeonLevel, Room classes
│   ├── bsp.py              # BSP tree algorithm
│   ├── cellular.py         # Cellular automata for caves
│   └── generator.py        # Hybrid generator orchestration
├── systems/
│   ├── combat.py           # Combat resolution, monster AI turns
│   ├── fov.py              # Shadowcasting field of view
│   ├── pathfinding.py      # A* pathfinding
│   └── input_handler.py    # Keyboard input processing
├── persistence/
│   └── database.py         # SQLite save/load system
├── ui/
│   ├── renderer.py         # Main rendering orchestration
│   ├── panels.py           # Panel renderers (map, stats, etc.)
│   └── colors.py           # Curses color scheme
└── utils/
    ├── dice.py             # Dice rolling utilities
    └── message_log.py      # Message queue for UI
```

### Key Algorithms
- **Map Generation**: BSP tree for room layout + Cellular Automata for cave feel
- **Field of View**: Recursive shadowcasting (8 octants)
- **Pathfinding**: A* with Manhattan distance heuristic
- **Combat**: d20 system with stat modifiers

### Persistence
The game uses SQLite for save/load (migrated from initial JSON implementation). All game state is preserved: player stats, equipment, inventory, dungeon levels, monsters, items, and boss defeat history.

## Credits

Developed as an AI agent challenge specification.
- Procedural generation: BSP tree + Cellular Automata hybrid
- FOV: Recursive shadowcasting algorithm
- Pathfinding: A* algorithm
- Persistence: SQLite3

## License

MIT License
