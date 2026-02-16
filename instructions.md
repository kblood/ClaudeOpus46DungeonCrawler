# Roguelike Dungeon Crawler - AI Agent Challenge Specification

## 🎯 Challenge Overview

Create a fully-featured procedurally-generated roguelike dungeon crawler in Python with tile-based movement, turn-based combat mechanics, equipment and inventory system, hybrid procedural generation (BSP + Cellular Automata), and a complete save/load system that transitions from JSON to SQLite. The game must feature ASCII/terminal graphics with color support, a multi-panel UI (map, stats, inventory, message log), 20 dungeon levels with boss encounters, and comprehensive gameplay systems.

**This challenge is designed for CONTINUOUS AUTONOMOUS EXECUTION over 6-8 hours.**

---

## ⚠️ CRITICAL EXECUTION RULES

**YOU MUST WORK CONTINUOUSLY WITHOUT STOPPING UNTIL ALL REQUIREMENTS ARE MET.**

### Forbidden Behaviors
1. ❌ NO mid-task pausing or "checking in"
2. ❌ NO permission seeking ("Should I proceed?", "Ready for next phase?")
3. ❌ NO approval gates between phases
4. ❌ NO waiting for feedback after completing features
5. ✅ ONLY stop for unresolvable blocking errors (missing system libraries, hardware issues)

### Expected Execution Pattern

**✅ CORRECT:**
```
Task 1 → commit → Task 2 → commit → Task 3 → commit → ...
→ Phase complete → immediately start next phase → continue...
→ All tasks done → final verification → session complete
```

**❌ INCORRECT:**
```
Task 1 → commit → "I've completed the setup, should I continue?"
Phase 1 done → "Phase 1 complete. Ready for Phase 2?"
```

### How to Know You're Done

Your session is NOT complete until ALL of these are verified:

- [ ] Git repository initialized with 50+ structured commits
- [ ] All 20 dungeon levels generate correctly with hybrid algorithm
- [ ] Player movement, collision, FOV work perfectly
- [ ] Combat system with stats (STR, DEX, CON, HP) fully functional
- [ ] Equipment system (weapon, armor, accessory slots) implemented
- [ ] Inventory management (pickup, drop, use, equip) works
- [ ] Enemy AI with pathfinding operational
- [ ] Boss encounters on levels 5, 10, 15, 20 implemented
- [ ] Experience and leveling system functional
- [ ] JSON save/load system working
- [ ] JSON-to-SQLite migration completed successfully
- [ ] All JSON code removed after SQLite verification
- [ ] Terminal UI with 4 panels (map, stats, inventory, log) rendering
- [ ] Color support for different entities/items
- [ ] Game loop with proper turn management
- [ ] Death/game over handling with statistics
- [ ] README.md with complete documentation
- [ ] Game is playable from start to finish without crashes

**Continue working through all phases until this ENTIRE checklist is complete.**

---

## 🤖 Subagent Delegation Strategy (Optional but Recommended)

### When to Use Subagents

Consider delegating these self-contained tasks to subagents to preserve main context:

1. **Procedural generation algorithm research** - BSP and cellular automata implementation details
2. **FOV/Line-of-sight algorithms** - Shadowcasting or raycasting implementation
3. **Pathfinding implementation** - A* algorithm for enemy AI
4. **SQLite schema design** - Database structure for game state persistence
5. **Color scheme selection** - Terminal color codes for different entity types
6. **ASCII art creation** - Enemy sprites, UI borders, title screen

### Subagent Configuration Examples

**For Claude Code (Anthropic):**
```
Custom Instructions: "You are a specialist in [topic]. Provide complete, 
production-ready code with no placeholders. Focus only on [specific task]. 
Return implementation details only, no setup or context."
```

**For GPT Codex (OpenAI):**
```
System Prompt: "Expert in [domain]. Generate complete implementation for 
[specific task]. Include error handling and edge cases. Code only, minimal 
explanation."
```

### Delegation Commands

**Claude Projects:**
```
@subagent-name [task description] - return complete implementation
```

**Cursor/Continue:**
```
/spawn [task description with specific requirements]
```

### Context Management Benefits

- Main agent maintains high-level architecture and integration
- Subagents dive deep into algorithmic details without cluttering main context
- Parallel progress on independent systems
- Preserves token budget for complex integration work

**Note:** Subagents are optional. You can complete everything in main context if preferred.

---

## 🛠️ Technical Constraints

- **Language**: Python 3.8+
- **Project Type**: Command-line terminal application
- **Core Dependencies Allowed**: 
  - `curses` (built-in on Unix/Mac, windows-curses on Windows)
  - Standard library only: `random`, `json`, `sqlite3`, `math`, `collections`, `dataclasses`, `enum`
- **No External Packages**: No numpy, tcod, libtcod, or other roguelike libraries
- **Version Control**: Git with structured commit messages
- **Platform**: Cross-platform (Windows, Mac, Linux)

---

## 📋 Git Workflow Requirements

### Repository Initialization
**First action**: Initialize git repository and create initial commit with .gitignore

### Commit Message Format
```
[PHASE-TASK] Category: Brief description (Xm)

Detailed explanation of changes
- Specific change 1
- Specific change 2

Dependencies: TASK-XX, TASK-YY (if applicable)
```

**Example:**
```
[P1-T02] Setup: Create core game engine structure (15m)

Implemented base classes for game state management
- Created Game class with main loop skeleton
- Added Entity base class for all game objects
- Implemented Position and Stats dataclasses

Dependencies: TASK-01
```

### Required Task Phases

#### Phase 1: Project Setup & Architecture (TASK-01 to TASK-05) - ~45 minutes
- TASK-01: Initialize git repository, create project structure, .gitignore
- TASK-02: Create core data structures (Position, Stats, Entity base class)
- TASK-03: Implement game engine skeleton (Game class, main loop)
- TASK-04: Set up curses terminal wrapper with error handling
- TASK-05: Create configuration system (constants, game settings)

#### Phase 2: Map Generation System (TASK-06 to TASK-12) - ~90 minutes
- TASK-06: Implement Tile class and map data structure
- TASK-07: Create BSP tree algorithm for room generation
- TASK-08: Implement room and corridor creation from BSP
- TASK-09: Add cellular automata algorithm for cave areas
- TASK-10: Create hybrid map generator (BSP + CA mixing)
- TASK-11: Implement stair placement (up/down stairs)
- TASK-12: Add map validation (connectivity, playability checks)

#### Phase 3: Core Gameplay - Movement & Vision (TASK-13 to TASK-17) - ~60 minutes
- TASK-13: Implement Player class with position and stats
- TASK-14: Add tile-based movement with collision detection
- TASK-15: Implement Field of View using shadowcasting algorithm
- TASK-16: Create dungeon level tracking and stair navigation
- TASK-17: Add exploration tracking (visited tiles, revealed map)

#### Phase 4: Combat System (TASK-18 to TASK-24) - ~90 minutes
- TASK-18: Create combat stats system (STR, DEX, CON, HP, AC)
- TASK-19: Implement damage calculation with dice rolls
- TASK-20: Create Monster base class with AI states
- TASK-21: Add basic monster types (goblin, orc, troll, etc.)
- TASK-22: Implement A* pathfinding for monster AI
- TASK-23: Create turn management system (player/monster turns)
- TASK-24: Add combat messaging and attack resolution

#### Phase 5: Items & Inventory (TASK-25 to TASK-32) - ~90 minutes
- TASK-25: Create Item base class and item types (weapon, armor, consumable)
- TASK-26: Implement equipment slots (weapon, armor, accessory)
- TASK-27: Create inventory system with capacity limits
- TASK-28: Add item generation with random properties
- TASK-29: Implement pickup/drop mechanics
- TASK-30: Create equipment system (equip/unequip with stat mods)
- TASK-31: Add consumable items (potions, scrolls) with effects
- TASK-32: Implement item spawning in dungeon generation

#### Phase 6: Progression & Boss Encounters (TASK-33 to TASK-37) - ~60 minutes
- TASK-33: Create experience and leveling system
- TASK-34: Implement stat increases on level up
- TASK-35: Add boss monster types with enhanced stats/abilities
- TASK-36: Create boss room generation for levels 5, 10, 15, 20
- TASK-37: Implement victory conditions and endgame handling

#### Phase 7: UI & Rendering (TASK-38 to TASK-43) - ~75 minutes
- TASK-38: Design 4-panel layout (map, stats, inventory, message log)
- TASK-39: Implement color scheme for entities and terrain
- TASK-40: Create stat panel renderer (HP, stats, level, XP)
- TASK-41: Implement inventory panel with scrolling
- TASK-42: Add message log with combat and event messages
- TASK-43: Create title screen and game over screen

#### Phase 8: Persistence - JSON System (TASK-44 to TASK-47) - ~45 minutes
- TASK-44: Design JSON save file schema for game state
- TASK-45: Implement entity serialization to JSON
- TASK-46: Create save game functionality (save on quit or manual save)
- TASK-47: Implement load game functionality with validation

#### Phase 9: Database Migration - JSON to SQLite (TASK-48 to TASK-54) - ~90 minutes
- TASK-48: Design comprehensive SQLite schema (tables for player, map, entities, items, game_state)
- TASK-49: Create database initialization and connection management
- TASK-50: Implement parallel SQLite save functions alongside JSON (don't remove JSON yet)
- TASK-51: Implement SQLite load functions with full game state restoration
- TASK-52: Add comprehensive verification tests (save/load cycle testing)
- TASK-53: **ONLY AFTER ALL SQLite FEATURES WORK**: Remove all JSON save/load code
- TASK-54: Final SQLite testing and cleanup (verify no JSON remnants)

#### Phase 10: Polish & Testing (TASK-55 to TASK-60) - ~60 minutes
- TASK-55: Add death handling with statistics display (kills, level reached, turns survived)
- TASK-56: Implement help screen with controls and mechanics explanation
- TASK-57: Add game settings (difficulty, permadeath toggle)
- TASK-58: Comprehensive playtesting of full game loop (level 1-20)
- TASK-59: Bug fixes and edge case handling
- TASK-60: Create README.md with installation, controls, and features

**After completing each task, commit IMMEDIATELY with the specified format, then proceed to the next task without stopping.**

---

## ⚙️ Functional Requirements

### 1. Procedural Map Generation

#### 1.1 Hybrid Algorithm
- Use **BSP (Binary Space Partitioning)** for primary dungeon structure
  - Split map recursively into regions
  - Create rectangular rooms in leaf nodes
  - Connect rooms with L-shaped corridors
- Apply **Cellular Automata** to 30-40% of rooms for organic cave feel
  - 4-5 generations with B678/S345678 rules (or similar)
  - Smooth walls while maintaining connectivity
- **Hybrid mixing**: Some levels purely BSP, some mixed, deeper levels more caves

#### 1.2 Map Features
- Map size: 80x40 tiles minimum
- Room sizes: 5x5 to 15x12 tiles
- Corridor width: 1-2 tiles
- Stairs: Upstairs and downstairs placed in separate rooms
- Wall types: Distinguish walls, floors, doors (optional)

#### 1.3 Validation
- Ensure all rooms are reachable (flood fill connectivity check)
- Guarantee player spawn is not in wall or adjacent to enemies
- Verify stairs are accessible from player start position

### 2. Player Character System

#### 2.1 Stats
- **STR (Strength)**: Affects melee damage (+1 damage per 2 STR above 10)
- **DEX (Dexterity)**: Affects AC and hit chance (+1 AC per 2 DEX above 10)
- **CON (Constitution)**: Affects HP (+2 HP per CON point)
- **HP (Hit Points)**: Starting 20 + CON*2, max increases on level up
- **AC (Armor Class)**: Base 10 + DEX modifier + armor bonus
- **Level**: Start at 1, max 20
- **XP (Experience)**: Track experience points with level-up thresholds

#### 2.2 Starting Character
```
Level: 1
HP: 30 (base 20 + CON 5 * 2)
STR: 12 (+1 damage)
DEX: 14 (+2 AC)
CON: 15 (+10 HP)
AC: 12 (base 10 + 2 from DEX)
Inventory: Basic sword (1d6 damage), Leather armor (+2 AC), 1 healing potion
```

#### 2.3 Leveling
- XP thresholds: level_n = 100 * n * (n + 1) / 2 (level 2 = 100, level 3 = 300, etc.)
- On level up: Player chooses stat to increase (+1 to STR, DEX, or CON)
- HP increases by 1d8 + CON modifier
- Full HP restoration on level up

### 3. Combat System

#### 3.1 Turn-Based Mechanics
- Player acts → all monsters act in sequence
- Action types: move, attack, use item, equip item, pick up item, wait

#### 3.2 Combat Resolution
```python
# Attack roll
attack_roll = d20() + attacker.str_modifier + attacker.weapon_bonus
if attack_roll >= defender.ac:
    damage = roll_damage(attacker.weapon) + attacker.str_modifier
    defender.hp -= max(1, damage)  # Minimum 1 damage on hit
```

#### 3.3 Damage Dice
- Unarmed: 1d3
- Basic weapons: 1d6 (sword, axe)
- Medium weapons: 1d8 (longsword, mace)
- Heavy weapons: 1d10 or 2d6 (greatsword)

#### 3.4 Death Handling
- Monster death: Drop items, grant XP, remove from map
- Player death: Game over screen with statistics, option to start new game or quit

### 4. Monster System

#### 4.1 Monster Types (Minimum 8 types)
Example monsters with scaling stats:

| Monster | HP | STR | DEX | CON | AC | Damage | XP | Levels |
|---------|----|----|----|----|-------|---------|-----|--------|
| Rat | 5 | 8 | 12 | 8 | 11 | 1d3 | 10 | 1-2 |
| Goblin | 12 | 10 | 13 | 10 | 12 | 1d4 | 25 | 1-4 |
| Orc | 25 | 14 | 10 | 14 | 13 | 1d6+2 | 50 | 3-8 |
| Skeleton | 18 | 11 | 14 | 12 | 14 | 1d6 | 40 | 4-9 |
| Troll | 45 | 16 | 8 | 16 | 12 | 2d6 | 100 | 7-12 |
| Wyvern | 60 | 16 | 14 | 16 | 16 | 2d6+3 | 150 | 10-15 |
| Demon | 80 | 18 | 12 | 18 | 17 | 2d8+2 | 250 | 13-18 |
| Dragon | 120 | 20 | 14 | 20 | 20 | 3d8 | 500 | 16-20 |

#### 4.2 AI Behavior
- **Idle**: Wander randomly when player not visible
- **Alert**: Move toward last known player position
- **Combat**: Use A* pathfinding to reach player and attack
- **Fleeing**: (Optional) Low HP monsters flee from player

#### 4.3 Boss Encounters
- Spawn on levels 5, 10, 15, 20 in dedicated boss rooms
- Boss rooms: Larger (12x12+), central placement, locked until monsters cleared (optional)
- Boss stats: 3x HP, +4 to all stats, +5 AC, double damage dice, 5x XP
- Boss types: Enhanced versions of regular monsters (Goblin King, Orc Warlord, Troll Chieftain, Ancient Dragon)

### 5. Item & Inventory System

#### 5.1 Item Types

**Weapons:**
- Dagger (1d4), Sword (1d6), Longsword (1d8), Greatsword (2d6)
- Magic weapons: +1 to +3 bonus to hit and damage

**Armor:**
- Leather (+2 AC), Chainmail (+4 AC), Plate (+6 AC)
- Magic armor: +1 to +3 bonus to AC

**Accessories:**
- Rings/Amulets: Stat bonuses (+1 to +3 to STR/DEX/CON)
- Bonus HP or resistance (optional)

**Consumables:**
- Health potions: Restore 2d6+2 HP
- Greater health potions: Restore 4d6+4 HP
- Scrolls (optional): Teleport, identify, magic mapping

#### 5.2 Inventory Management
- **Capacity**: 20 item slots
- **Weight** (optional): Track encumbrance
- **Operations**:
  - Pick up items (press 'g' on item tile)
  - Drop items (select from inventory)
  - Use consumables (select from inventory)
  - Equip weapons/armor/accessories
  - View item details (stats, effects)

#### 5.3 Equipment Slots
```
Weapon Slot: [Equipped weapon or empty]
Armor Slot: [Equipped armor or empty]
Accessory Slot: [Equipped accessory or empty]
Inventory (20 slots): [Items list with quantities]
```

#### 5.4 Item Generation
- Random item drops from monsters (30% chance)
- Items spawn in rooms during generation (2-5 items per level)
- Rarity tiers: Common (70%), Uncommon (20%), Rare (8%), Epic (2%)
- Higher dungeon levels have better loot tables

### 6. Field of View (FOV)

#### 6.1 Algorithm
- Implement **Shadowcasting** for realistic vision
- FOV radius: 8 tiles
- Walls block vision
- Lit tiles: Currently visible (bright)
- Explored tiles: Previously seen (dim/gray)
- Unexplored tiles: Hidden (not rendered or show as black)

#### 6.2 Exploration
- Track explored tiles separately from visibility
- Render explored but not visible tiles as dim/memorized
- Items and monsters only visible in current FOV

### 7. Persistence System

#### 7.1 JSON Phase (Initial Implementation)

**File: savegame.json**
```json
{
  "version": "1.0",
  "player": {
    "position": {"x": 10, "y": 15, "dungeon_level": 3},
    "stats": {"hp": 45, "max_hp": 50, "str": 14, "dex": 12, "con": 16, "level": 3, "xp": 450},
    "equipment": {
      "weapon": {"name": "Longsword", "damage": "1d8", "bonus": 1},
      "armor": {"name": "Chainmail", "ac_bonus": 4},
      "accessory": null
    },
    "inventory": [
      {"type": "consumable", "name": "Health Potion", "quantity": 3},
      {"type": "weapon", "name": "Dagger", "damage": "1d4"}
    ]
  },
  "dungeon": {
    "current_level": 3,
    "levels": {
      "3": {
        "tiles": "[[compressed tile data]]",
        "explored": "[[compressed boolean array]]",
        "monsters": [
          {"type": "Orc", "position": {"x": 25, "y": 30}, "hp": 20, "stats": {...}}
        ],
        "items": [
          {"type": "weapon", "name": "Sword", "position": {"x": 15, "y": 20}}
        ]
      }
    }
  },
  "game_state": {
    "turn_count": 1250,
    "kills": 45,
    "bosses_defeated": ["Goblin King"]
  }
}
```

#### 7.2 SQLite Phase (Migration Target)

**Schema Design:**
```sql
-- Game metadata
CREATE TABLE game_state (
    id INTEGER PRIMARY KEY,
    version TEXT,
    turn_count INTEGER,
    current_dungeon_level INTEGER,
    created_at TIMESTAMP,
    last_saved TIMESTAMP
);

-- Player data
CREATE TABLE player (
    id INTEGER PRIMARY KEY,
    game_id INTEGER,
    position_x INTEGER,
    position_y INTEGER,
    dungeon_level INTEGER,
    hp INTEGER,
    max_hp INTEGER,
    str INTEGER,
    dex INTEGER,
    con INTEGER,
    level INTEGER,
    xp INTEGER,
    kills INTEGER,
    FOREIGN KEY (game_id) REFERENCES game_state(id)
);

-- Equipment (one row per game)
CREATE TABLE equipment (
    id INTEGER PRIMARY KEY,
    player_id INTEGER,
    weapon_name TEXT,
    weapon_damage TEXT,
    weapon_bonus INTEGER,
    armor_name TEXT,
    armor_ac_bonus INTEGER,
    accessory_name TEXT,
    accessory_effect TEXT,
    FOREIGN KEY (player_id) REFERENCES player(id)
);

-- Inventory items
CREATE TABLE inventory (
    id INTEGER PRIMARY KEY,
    player_id INTEGER,
    item_type TEXT,
    item_name TEXT,
    item_data TEXT, -- JSON blob for complex item properties
    quantity INTEGER,
    slot_index INTEGER,
    FOREIGN KEY (player_id) REFERENCES player(id)
);

-- Dungeon levels (one row per level)
CREATE TABLE dungeon_levels (
    id INTEGER PRIMARY KEY,
    game_id INTEGER,
    level_number INTEGER,
    tiles_data BLOB, -- Compressed tile array
    explored_data BLOB, -- Compressed boolean array
    FOREIGN KEY (game_id) REFERENCES game_state(id)
);

-- Monsters on each level
CREATE TABLE monsters (
    id INTEGER PRIMARY KEY,
    level_id INTEGER,
    monster_type TEXT,
    position_x INTEGER,
    position_y INTEGER,
    hp INTEGER,
    max_hp INTEGER,
    str INTEGER,
    dex INTEGER,
    con INTEGER,
    ac INTEGER,
    is_boss BOOLEAN,
    FOREIGN KEY (level_id) REFERENCES dungeon_levels(id)
);

-- Items on map
CREATE TABLE items (
    id INTEGER PRIMARY KEY,
    level_id INTEGER,
    item_type TEXT,
    item_name TEXT,
    item_data TEXT,
    position_x INTEGER,
    position_y INTEGER,
    FOREIGN KEY (level_id) REFERENCES dungeon_levels(id)
);

-- Boss defeat tracking
CREATE TABLE bosses_defeated (
    id INTEGER PRIMARY KEY,
    game_id INTEGER,
    boss_name TEXT,
    level_defeated INTEGER,
    turn_count INTEGER,
    FOREIGN KEY (game_id) REFERENCES game_state(id)
);
```

#### 7.3 Migration Process (CRITICAL)

**Phase A: Implement SQLite in Parallel**
1. Keep all JSON save/load code fully functional
2. Implement SQLite save functions that write to DB alongside JSON
3. Implement SQLite load functions that read from DB
4. Add debug mode that saves to both and compares results
5. Test thoroughly: Save game → Load from SQLite → Verify all data matches JSON

**Phase B: Verification Checklist**
Before removing JSON code, verify SQLite handles:
- [ ] Player position, stats, level, XP restore correctly
- [ ] Equipment (weapon, armor, accessory) loads with proper bonuses
- [ ] All inventory items restore with correct quantities and properties
- [ ] Current dungeon level and map tiles restore exactly
- [ ] Explored tiles array matches pre-save state
- [ ] All monsters on current level restore with correct positions and HP
- [ ] Items on ground restore at correct positions
- [ ] Boss defeat history persists
- [ ] Turn count and kill statistics accurate
- [ ] Can save/load multiple times without data corruption

**Phase C: Remove JSON Code**
- ONLY after ALL verification checks pass
- Remove json import statements
- Delete JSON save functions
- Delete JSON load functions
- Remove JSON file I/O code
- Update menu system to remove JSON references
- Run full playthrough test (play 5+ levels, save, quit, load, continue)

### 8. User Interface

#### 8.1 Layout
```
┌─────────────────────────────────────────────────────────────────────────┬─────────────────────┐
│ MAP PANEL (60x30)                                                       │ STATS PANEL (19x15) │
│                                                                         │                     │
│ ########  ############                                                  │ Player: Adventurer  │
│ #......####............#                                                │ Level: 3  XP: 450   │
│ #......#  #............#                                                │ HP: 45/50  ████░░░  │
│ #...@..#  #...o........#                                                │                     │
│ #......####..g.........#                                                │ STR: 14  (+2)       │
│ ########  #............#                                                │ DEX: 12  (+1)       │
│           #..........$.#                                                │ CON: 16  (+3)       │
│           #####+######+#                                                │ AC: 13              │
│                                                                         │                     │
│                                                                         │ Weapon: Longsword+1 │
│                                                                         │ Armor: Chainmail    │
│                                                                         │ Accessory: None     │
│                                                                         │                     │
│                                                                         │ Kills: 45           │
│                                                                         │ Dungeon Level: 3/20 │
├─────────────────────────────────────────────────────────────────────────┼─────────────────────┤
│ MESSAGE LOG (60x8)                                                      │ INVENTORY (19x15)   │
│                                                                         │                     │
│ > You hit the Orc for 7 damage!                                        │ [a] Health Potion x3│
│ > The Orc attacks you for 4 damage!                                    │ [b] Dagger (1d4)    │
│ > You hit the Orc for 8 damage. The Orc dies!                          │ [c] Scroll of Map   │
│ > You gained 50 XP!                                                     │ [d] Gold Ring (+1)  │
│ > You see a Health Potion here. [g to pick up]                         │                     │
│ > Level 3 of the dungeon. Beware!                                      │ (15/20 slots used)  │
│                                                                         │                     │
│                                                                         │ [i] Inventory       │
└─────────────────────────────────────────────────────────────────────────┴─────────────────────┘

[?] Help  [S] Save  [Q] Quit  |  Arrows: Move  [g] Get  [a-z] Use Item  [e] Equip
```

#### 8.2 Color Scheme
- **Player (@)**: Bright white or yellow
- **Monsters**: Red (normal), Magenta (bosses)
- **Items**: Yellow (weapons), Cyan (armor), Green (potions), Blue (scrolls)
- **Terrain**: Gray (walls), Dark gray (floor), White (corridors)
- **UI**: White text, Cyan borders
- **HP Bar**: Green (high), Yellow (medium), Red (low)

#### 8.3 Controls
- **Arrow keys / WASD**: Movement
- **g**: Pick up item
- **i**: Open inventory panel
- **e**: Equip item from inventory
- **u**: Use consumable
- **d**: Drop item
- **</>**: Use stairs (up/down)
- **S**: Save game
- **Q**: Quit (with save prompt)
- **?**: Help screen
- **Enter**: Confirm selections
- **Esc**: Cancel/Close menus

### 9. Game Loop

#### 9.1 Main Loop Structure
```python
while game_running:
    render_ui()  # Redraw all panels

    if player_turn:
        action = get_player_input()  # Blocking input
        result = process_player_action(action)

        if result.turn_used:
            player_turn = False
            update_fov()

    else:  # Monster turns
        for monster in current_level.monsters:
            if monster.is_alive():
                monster_ai(monster, player)

        player_turn = True

    check_death()  # Player or monsters
    check_level_change()  # Stairs used
    check_victory()  # All bosses defeated
```

#### 9.2 State Management
- Game state enum: MAIN_MENU, PLAYING, INVENTORY_OPEN, GAME_OVER, VICTORY
- Handle state transitions cleanly
- Pause game loop when in menus

---

## ✅ Evaluation Criteria

### Must-Have (Core Requirements) - 100% Required

- [ ] Git repository with 50+ commits following specified format
- [ ] Procedural dungeon generation (BSP + Cellular Automata hybrid)
- [ ] 20 dungeon levels with appropriate difficulty scaling
- [ ] Player character with stats (STR, DEX, CON, HP, AC)
- [ ] Tile-based movement with collision detection
- [ ] Field of View using shadowcasting
- [ ] Turn-based combat with damage calculation
- [ ] At least 8 different monster types with AI
- [ ] A* pathfinding for monster movement
- [ ] Boss encounters on levels 5, 10, 15, 20
- [ ] Experience and leveling system
- [ ] Equipment system (weapon, armor, accessory slots)
- [ ] Inventory management (20 slots, pickup/drop/use)
- [ ] At least 10 different item types
- [ ] Consumable items with effects
- [ ] SQLite save/load system (fully migrated from JSON)
- [ ] Terminal UI with 4 panels (map, stats, inventory, log)
- [ ] Color support for entities and items
- [ ] Death handling with statistics
- [ ] README.md with complete documentation
- [ ] Game playable from level 1 to 20 without crashes

### Should-Have (Enhanced Features) - Strongly Recommended

- [ ] Boss rooms with special generation
- [ ] Item rarity tiers (common/uncommon/rare/epic)
- [ ] Magic weapons and armor with bonuses
- [ ] Level-up stat selection (player choice)
- [ ] Multiple save slots in SQLite
- [ ] Help screen with controls and mechanics
- [ ] Title screen with ASCII art
- [ ] Victory screen when all bosses defeated
- [ ] Combat animations (text-based, brief delays)
- [ ] Sound effects via terminal bell (optional, subtle)

### Nice-to-Have (Bonus Features) - Optional

- [ ] Procedural enemy generation (random stat ranges per type)
- [ ] Magic item generation with random enchantments
- [ ] Item identification system (unknown items need identification scroll)
- [ ] Monster knowledge system (learn stats/abilities after encounters)
- [ ] Monster memory panel (bestiary with discovered info)
- [ ] Status effects (poison, stun, regeneration)
- [ ] Hunger system (food consumption over time)
- [ ] Character classes with different starting stats
- [ ] Multiple dungeon branches or biomes
- [ ] Leaderboard tracking best runs in SQLite

---

## 📊 Success Metrics

### Compilation & Execution
- [ ] No syntax errors
- [ ] Runs on Python 3.8+ on all platforms (Windows/Mac/Linux)
- [ ] No crashes during 30-minute playthrough
- [ ] Curses initializes properly with fallback error messages

### Functional Testing
- [ ] Can generate and navigate all 20 levels
- [ ] Combat resolves correctly (hit/miss, damage, death)
- [ ] FOV updates correctly with movement
- [ ] Items can be picked up, used, equipped, dropped
- [ ] Can save and load game state perfectly via SQLite
- [ ] All UI panels render without overlaps or glitches
- [ ] Bosses spawn and behave correctly

### Git Quality
- [ ] 50+ commits with structured messages
- [ ] Commits grouped by phase with proper task numbering
- [ ] Commit message format followed consistently
- [ ] Duration estimates present in commits
- [ ] Dependency tracking in commit messages

### Code Quality
- [ ] Clean class hierarchy (Entity → Player/Monster/Item)
- [ ] Separation of concerns (rendering, game logic, data)
- [ ] Docstrings for major classes and functions
- [ ] Type hints used throughout
- [ ] Error handling for file I/O and user input
- [ ] No hardcoded magic numbers (use constants)

### Performance
- [ ] Map generation < 0.5 seconds per level
- [ ] FOV calculation < 0.1 seconds
- [ ] Pathfinding < 0.05 seconds per monster
- [ ] UI renders at 30+ FPS (subjective smoothness)
- [ ] Save/load operations < 2 seconds

### Time Benchmarking
- **Expected Human Expert Time**: 20-30 hours
- **Expected AI Agent Time**: 6-8 hours (with extended thinking/planning)
- **Minimum Acceptable Time**: Under 12 hours
- **Stretch Goal**: Under 6 hours with all bonus features

---

## 🏗️ Implementation Guidance

### Architecture Recommendations

**File Structure:**
```
roguelike_dungeon/
├── main.py                 # Entry point, main game loop
├── game.py                 # Game class, state management
├── config.py               # Constants, settings, color definitions
├── entities/
│   ├── __init__.py
│   ├── entity.py           # Base Entity class
│   ├── player.py           # Player class
│   ├── monster.py          # Monster class, AI
│   └── item.py             # Item classes (Weapon, Armor, Consumable)
├── map_generation/
│   ├── __init__.py
│   ├── tile.py             # Tile class
│   ├── dungeon_map.py      # Map data structure
│   ├── bsp.py              # BSP algorithm
│   ├── cellular.py         # Cellular automata
│   └── generator.py        # Hybrid generator, orchestration
├── systems/
│   ├── __init__.py
│   ├── combat.py           # Combat resolution, damage calculation
│   ├── fov.py              # Field of view shadowcasting
│   ├── pathfinding.py      # A* algorithm
│   └── inventory.py        # Inventory management logic
├── persistence/
│   ├── __init__.py
│   ├── database.py         # SQLite connection, schema, queries
│   └── serialization.py    # Game state to/from DB
├── ui/
│   ├── __init__.py
│   ├── renderer.py         # Main UI rendering orchestration
│   ├── panels.py           # Individual panel renderers
│   └── colors.py           # Color scheme definitions
├── utils/
│   ├── __init__.py
│   ├── dice.py             # Dice rolling utilities
│   ├── math_utils.py       # Distance, geometry helpers
│   └── message_log.py      # Message queue for UI
├── .gitignore
└── README.md
```

### Key APIs and Algorithms

#### Shadowcasting FOV (Python pseudocode)
```python
def compute_fov(origin, radius, is_blocking):
    visible = set()
    visible.add(origin)

    for octant in range(8):
        cast_light(origin, 1, 1.0, 0.0, radius, 
                   multipliers[octant], is_blocking, visible)

    return visible

def cast_light(origin, row, start_slope, end_slope, radius, 
               multipliers, is_blocking, visible):
    # Recursive shadowcasting implementation
    # See roguebasin.com/index.php/FOV_using_recursive_shadowcasting
```

#### A* Pathfinding
```python
from heapq import heappush, heappop

def astar(start, goal, passable):
    frontier = []
    heappush(frontier, (0, start))
    came_from = {start: None}
    cost_so_far = {start: 0}

    while frontier:
        current = heappop(frontier)[1]

        if current == goal:
            break

        for next_pos in neighbors(current):
            if not passable(next_pos):
                continue

            new_cost = cost_so_far[current] + 1
            if next_pos not in cost_so_far or new_cost < cost_so_far[next_pos]:
                cost_so_far[next_pos] = new_cost
                priority = new_cost + heuristic(goal, next_pos)
                heappush(frontier, (priority, next_pos))
                came_from[next_pos] = current

    return reconstruct_path(came_from, start, goal)
```

#### BSP Tree for Dungeon
```python
class BSPNode:
    def __init__(self, x, y, width, height):
        self.x, self.y = x, y
        self.width, self.height = width, height
        self.left = None
        self.right = None
        self.room = None

    def split(self, min_size=7):
        if self.left or self.right:
            return False

        # Choose split orientation
        split_horizontally = random.choice([True, False])
        if self.width > self.height * 1.25:
            split_horizontally = False
        elif self.height > self.width * 1.25:
            split_horizontally = True

        max_size = (self.height if split_horizontally else self.width) - min_size
        if max_size <= min_size:
            return False

        split_pos = random.randint(min_size, max_size)

        if split_horizontally:
            self.left = BSPNode(self.x, self.y, self.width, split_pos)
            self.right = BSPNode(self.x, self.y + split_pos, 
                                self.width, self.height - split_pos)
        else:
            self.left = BSPNode(self.x, self.y, split_pos, self.height)
            self.right = BSPNode(self.x + split_pos, self.y, 
                                self.width - split_pos, self.height)

        return True
```

#### SQLite Save Example
```python
import sqlite3

def save_game(game_state, db_path='savegame.db'):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Save game metadata
    cursor.execute('''
        INSERT INTO game_state (version, turn_count, current_dungeon_level, last_saved)
        VALUES (?, ?, ?, datetime('now'))
    ''', ('1.0', game_state.turn_count, game_state.current_level))

    game_id = cursor.lastrowid

    # Save player
    cursor.execute('''
        INSERT INTO player (game_id, position_x, position_y, dungeon_level,
                           hp, max_hp, str, dex, con, level, xp, kills)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (game_id, game_state.player.x, game_state.player.y, 
          game_state.current_level, game_state.player.hp, 
          game_state.player.max_hp, game_state.player.str, 
          game_state.player.dex, game_state.player.con,
          game_state.player.level, game_state.player.xp,
          game_state.player.kills))

    player_id = cursor.lastrowid

    # Save equipment
    weapon = game_state.player.equipment.weapon
    armor = game_state.player.equipment.armor
    cursor.execute('''
        INSERT INTO equipment (player_id, weapon_name, weapon_damage, 
                              armor_name, armor_ac_bonus)
        VALUES (?, ?, ?, ?, ?)
    ''', (player_id, weapon.name if weapon else None,
          weapon.damage if weapon else None,
          armor.name if armor else None,
          armor.ac_bonus if armor else None))

    # Save inventory items
    for idx, item in enumerate(game_state.player.inventory):
        cursor.execute('''
            INSERT INTO inventory (player_id, item_type, item_name, 
                                  item_data, quantity, slot_index)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (player_id, item.type, item.name, 
              json.dumps(item.properties), item.quantity, idx))

    # ... (continue for monsters, items, dungeon levels)

    conn.commit()
    conn.close()
```

### Common Edge Cases

1. **Monster pathfinding fails (no path to player)**
   - Monster should wander randomly or wait
   - Don't crash or freeze

2. **Player level up during combat**
   - Pause combat, show level up screen
   - Player chooses stat, then resume combat

3. **Inventory full when picking up item**
   - Display message "Inventory full!"
   - Don't pick up item, leave on ground

4. **Save file corruption**
   - Catch SQLite exceptions
   - Display error message, offer to start new game
   - Don't crash

5. **Terminal too small for UI**
   - Check terminal size on startup
   - Display error message if below 80x30
   - Don't attempt to render

6. **FOV reveals stairs or items**
   - Immediately show in UI/log
   - Highlight stairs visually

7. **Boss killed but player dies simultaneously**
   - Game over takes precedence
   - Record boss kill in statistics

8. **Loading game with different code version**
   - Check version in DB
   - Migrate data if possible or warn user

---

## 📦 Deliverables

### Required Files

1. **Source Code**: All .py files following architecture above
2. **Database Schema**: Documented in comments or separate SQL file
3. **README.md**: See template below
4. **Git Repository**: With complete commit history

### README.md Template
```markdown
# Roguelike Dungeon Crawler

A procedurally-generated roguelike dungeon crawler with ASCII graphics, built in Python.

## Features

- 20 procedurally-generated dungeon levels using hybrid BSP + Cellular Automata
- Turn-based tactical combat with stats (STR, DEX, CON, HP, AC)
- 8+ monster types with AI pathfinding
- Boss encounters on levels 5, 10, 15, 20
- Equipment system with weapons, armor, and accessories
- Experience and leveling with stat progression
- Inventory management with consumable items
- Field of view with shadowcasting
- SQLite-based save/load system
- Color terminal UI with 4 panels (map, stats, inventory, message log)

## Installation

### Requirements
- Python 3.8 or higher
- `curses` library (built-in on Unix/Mac, install `windows-curses` on Windows)

### Windows
```bash
pip install windows-curses
```

### Unix/Mac
No additional dependencies required.

## How to Play

### Starting the Game
```bash
python main.py
```

### Controls
- **Arrow Keys / WASD**: Move character
- **g**: Pick up item
- **i**: Open inventory
- **e**: Equip item from inventory
- **u**: Use consumable item
- **d**: Drop item
- **< / >**: Use stairs (up/down)
- **S**: Save game
- **Q**: Quit (prompts to save)
- **?**: Help screen

### Objective
Descend through 20 dungeon levels, defeat bosses on levels 5, 10, 15, and 20, 
and reach the bottom of the dungeon. Collect equipment, level up, and survive!

### Combat
- Combat is turn-based: you move, then all enemies move
- Attack by moving into an enemy
- Your damage is based on STR and equipped weapon
- Defense (AC) is based on DEX and equipped armor
- Health potions restore HP

### Character Stats
- **STR (Strength)**: Increases melee damage
- **DEX (Dexterity)**: Increases AC and hit chance
- **CON (Constitution)**: Increases maximum HP
- **Level**: Gain XP by defeating monsters, level up to increase stats

## Development

### Project Structure
- `main.py`: Entry point and main game loop
- `game.py`: Core game state management
- `entities/`: Player, monsters, items
- `map_generation/`: Procedural dungeon algorithms
- `systems/`: Combat, FOV, pathfinding, inventory
- `persistence/`: SQLite save/load system
- `ui/`: Terminal rendering and panels

### Testing
Run a full playthrough to test all systems. Save and load functionality 
should preserve all game state perfectly.

## Credits

Developed as an AI agent challenge specification.
Procedural generation: BSP tree + Cellular Automata hybrid
FOV: Recursive shadowcasting algorithm
Pathfinding: A* algorithm

## License

MIT License (or specify your license)
```

---

## 🚀 Execution Checklist

### Before You Start
- [ ] Read entire specification thoroughly
- [ ] Understand autonomous execution requirement (no stopping)
- [ ] Review SQLite migration process (JSON → SQLite → remove JSON)
- [ ] Verify Python 3.8+ installed
- [ ] Check curses availability (install windows-curses if on Windows)
- [ ] Confirm git installed and configured

### During Development
- [ ] Commit after every task completion (no exceptions)
- [ ] Use exact commit message format specified
- [ ] Test features immediately after implementation
- [ ] Do NOT stop to ask permission between phases
- [ ] Do NOT wait for approval after completing milestones
- [ ] Keep JSON code until ALL SQLite features verified
- [ ] Run game frequently to catch bugs early

### Before Declaring Complete
- [ ] Run validation script (see below)
- [ ] Playthrough test: Play from level 1 to at least level 10
- [ ] Save game at level 5, quit, reload, verify all state restored
- [ ] Verify NO JSON code remains (only SQLite)
- [ ] Kill a boss and verify it's recorded in database
- [ ] Check all UI panels render correctly
- [ ] Test inventory: pickup, drop, use, equip all work
- [ ] Verify README.md is complete and accurate
- [ ] Count commits (should be 50+)
- [ ] Review commit messages for format compliance
- [ ] Run game on clean Python environment

### Validation Script
Save as `validate.sh` or `validate.py`:

```python
#!/usr/bin/env python3
import os
import subprocess
import sqlite3

def validate():
    checks = []

    # Check git repository
    checks.append(("Git initialized", os.path.exists('.git')))

    # Count commits
    try:
        result = subprocess.run(['git', 'log', '--oneline'], 
                              capture_output=True, text=True)
        commit_count = len(result.stdout.strip().split('
'))
        checks.append((f"Commits (need 50+)", commit_count >= 50))
    except:
        checks.append(("Commit count", False))

    # Check required files
    required_files = ['main.py', 'game.py', 'README.md']
    for file in required_files:
        checks.append((f"File: {file}", os.path.exists(file)))

    # Check SQLite database after running game
    if os.path.exists('savegame.db'):
        try:
            conn = sqlite3.connect('savegame.db')
            cursor = conn.cursor()

            # Check tables exist
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            required_tables = ['game_state', 'player', 'equipment', 
                             'inventory', 'dungeon_levels', 'monsters', 'items']
            for table in required_tables:
                checks.append((f"Table: {table}", table in tables))

            conn.close()
        except Exception as e:
            checks.append(("SQLite validation", False))
    else:
        checks.append(("SQLite DB exists", False))

    # Check for JSON code (should be absent)
    try:
        with open('persistence/database.py', 'r') as f:
            content = f.read()
            has_json_import = 'import json' in content and 'json.dump' in content
            checks.append(("JSON code removed", not has_json_import))
    except:
        pass

    # Print results
    print("\n=== Validation Results ===\n")
    passed = 0
    total = len(checks)

    for check_name, result in checks:
        status = "✓" if result else "✗"
        print(f"{status} {check_name}")
        if result:
            passed += 1

    print(f"\n{passed}/{total} checks passed")

    if passed == total:
        print("\n🎉 ALL CHECKS PASSED! Challenge complete.")
    else:
        print("\n⚠️  Some checks failed. Review requirements.")

if __name__ == '__main__':
    validate()
```

---

## 🎓 Final Reminders & Agent-Specific Notes

### Critical Reminders

1. **DO NOT STOP** until all 60 tasks are complete and validation passes
2. **COMMIT AFTER EVERY TASK** - no exceptions, use exact format
3. **JSON → SQLite migration**: Keep JSON until SQLite 100% verified, then remove
4. **Test as you build**: Run game after each major phase
5. **Boss encounters** are mandatory on levels 5, 10, 15, 20
6. **50+ commits minimum** with proper formatting and task numbers
7. **README.md** must be comprehensive with installation and gameplay instructions
8. **Curses compatibility**: Handle Windows (windows-curses) and Unix gracefully
9. **SQLite is the final persistence system** - verify no JSON remnants
10. **Playthrough test before completion**: Play to level 10+, save/load, verify

### Expected Duration
- **Full completion**: 6-8 hours with focused work
- **With bonus features**: 8-10 hours
- **Rushing (not recommended)**: 4-6 hours (may miss edge cases)

### Difficulty Rating
**8/10** - Complex system integration, procedural generation, database migration

### Platform-Specific Tips

**For Claude Code (Anthropic):**
- Leverage extended thinking for complex algorithms (BSP, shadowcasting, A*)
- Use subagents for isolated systems (pathfinding, FOV, SQL schema)
- Take time to plan SQLite migration carefully before implementation

**For GPT-4 Codex (OpenAI):**
- Use comments extensively to maintain context
- Break large files into focused modules
- Regularly test incremental changes

**For Cursor / Continue:**
- Use `/spawn` for parallel work on independent systems
- Commit frequently to checkpoint progress
- Leverage git history to track what's been implemented

### Capability-Specific Advice

**If you have extended thinking:**
- Use it for procedural generation algorithms
- Plan SQLite schema carefully
- Design UI layout before implementing

**If you can use subagents:**
- Delegate FOV algorithm research and implementation
- Offload pathfinding A* implementation
- Have subagent design SQLite schema

**If working in single context:**
- Implement sequentially, phase by phase
- Test after each phase before moving forward
- Use comments and docstrings extensively for context retention

---

**🎯 BEGIN AUTONOMOUS DEVELOPMENT NOW. DO NOT WAIT FOR FURTHER INSTRUCTIONS.**

Work continuously through all 60 tasks across 10 phases. Commit after each task. 
Test regularly. Migrate from JSON to SQLite carefully. Remove JSON only after 
full verification. Create a polished, playable roguelike dungeon crawler.

**Your goal: A complete, bug-free, 20-level roguelike with SQLite persistence 
and 50+ commits in 6-8 hours. Start with TASK-01 immediately.**
