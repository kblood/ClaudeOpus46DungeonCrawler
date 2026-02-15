"""Monster class with AI states and monster type definitions."""
from __future__ import annotations
import random
from enum import Enum, auto
from typing import Optional, List, TYPE_CHECKING

from entities.entity import Entity, Position, Stats
from config import COLOR_MONSTER, COLOR_BOSS, BOSS_LEVELS

if TYPE_CHECKING:
    from map_generation.dungeon_map import DungeonLevel
    from game import Game


class AIState(Enum):
    IDLE = auto()
    ALERT = auto()
    COMBAT = auto()
    FLEEING = auto()


class Monster(Entity):
    """A monster entity with AI behavior."""

    def __init__(self, pos: Position, name: str, char: str, stats: Stats,
                 damage_dice: str, xp_value: int, color: int = COLOR_MONSTER,
                 is_boss: bool = False):
        super().__init__(pos, name, char, color)
        self.stats = stats
        self.damage_dice = damage_dice
        self.xp_value = xp_value
        self.is_boss = is_boss
        self.ai_state = AIState.IDLE
        self.last_known_player_pos: Optional[Position] = None
        self.alert_turns: int = 0

    def get_description(self) -> str:
        boss_str = " [BOSS]" if self.is_boss else ""
        return f"{self.name}{boss_str} (HP: {self.stats.hp}/{self.stats.max_hp})"


# Monster type definitions: (name, char, hp, str, dex, con, ac, damage, xp, min_level, max_level)
MONSTER_TYPES = [
    ("Rat",      'r', 5,   8,  12, 8,  11, "1d3",   10,  1,  2),
    ("Goblin",   'g', 12,  10, 13, 10, 12, "1d4",   25,  1,  4),
    ("Orc",      'o', 25,  14, 10, 14, 13, "1d6+2", 50,  3,  8),
    ("Skeleton", 's', 18,  11, 14, 12, 14, "1d6",   40,  4,  9),
    ("Troll",    'T', 45,  16, 8,  16, 12, "2d6",   100, 7,  12),
    ("Wyvern",   'W', 60,  16, 14, 16, 16, "2d6+3", 150, 10, 15),
    ("Demon",    'D', 80,  18, 12, 18, 17, "2d8+2", 250, 13, 18),
    ("Dragon",   'R', 120, 20, 14, 20, 20, "3d8",   500, 16, 20),
]

BOSS_TYPES = {
    5:  ("Goblin King",    'G', 3),
    10: ("Orc Warlord",    'O', 3),
    15: ("Troll Chieftain", 'C', 3),
    20: ("Ancient Dragon",  'A', 3),
}


def create_monster(template_idx: int, pos: Position) -> Monster:
    """Create a monster from a template index."""
    t = MONSTER_TYPES[template_idx]
    name, char, hp, str_, dex, con, ac, dmg, xp, _, _ = t
    stats = Stats(hp=hp, max_hp=hp, strength=str_, dexterity=dex,
                  constitution=con, ac=ac, level=1)
    return Monster(pos, name, char, stats, dmg, xp)


def create_boss(level_num: int, pos: Position) -> Monster:
    """Create a boss monster for the given level."""
    if level_num not in BOSS_TYPES:
        return create_monster(len(MONSTER_TYPES) - 1, pos)

    boss_name, boss_char, multiplier = BOSS_TYPES[level_num]

    # Find base monster type for this level
    base_idx = 0
    for i, t in enumerate(MONSTER_TYPES):
        if t[9] <= level_num <= t[10]:
            base_idx = i

    base = MONSTER_TYPES[base_idx]
    _, _, hp, str_, dex, con, ac, dmg, xp, _, _ = base

    # Boss stats: 3x HP, +4 all stats, +5 AC, 5x XP
    stats = Stats(
        hp=hp * multiplier,
        max_hp=hp * multiplier,
        strength=str_ + 4,
        dexterity=dex + 4,
        constitution=con + 4,
        ac=ac + 5,
        level=level_num
    )

    # Double damage dice
    parts = dmg.split('d')
    if '+' in parts[-1]:
        d_parts = parts[-1].split('+')
        new_dmg = f"{int(parts[0]) * 2}d{d_parts[0]}+{int(d_parts[1]) * 2}"
    else:
        new_dmg = f"{int(parts[0]) * 2}d{parts[-1]}"

    return Monster(pos, boss_name, boss_char, stats, new_dmg, xp * 5,
                   COLOR_BOSS, is_boss=True)


def get_eligible_monsters(level_num: int) -> List[int]:
    """Get indices of monster types eligible for a dungeon level."""
    eligible = []
    for i, t in enumerate(MONSTER_TYPES):
        if t[9] <= level_num <= t[10]:
            eligible.append(i)
    if not eligible:
        # Fallback: use last monster type
        eligible = [len(MONSTER_TYPES) - 1]
    return eligible


def spawn_monsters_for_level(dungeon: DungeonLevel, level_num: int) -> None:
    """Spawn monsters appropriate for the dungeon level."""
    from config import MONSTERS_PER_LEVEL_BASE, MONSTERS_PER_LEVEL_SCALE

    num_monsters = MONSTERS_PER_LEVEL_BASE + level_num * MONSTERS_PER_LEVEL_SCALE // 2
    eligible = get_eligible_monsters(level_num)

    for _ in range(num_monsters):
        if not dungeon.rooms:
            break
        room = random.choice(dungeon.rooms)
        if room.is_boss_room and level_num in BOSS_LEVELS:
            continue  # Don't spawn regular monsters in boss rooms

        for attempt in range(10):
            x = random.randint(room.x + 1, max(room.x + 1, room.x2 - 2))
            y = random.randint(room.y + 1, max(room.y + 1, room.y2 - 2))

            if dungeon.is_passable(x, y) and not dungeon.get_monster_at(x, y):
                # Don't spawn on stairs
                if (x, y) == (dungeon.stairs_up.x, dungeon.stairs_up.y):
                    continue
                if (x, y) == (dungeon.stairs_down.x, dungeon.stairs_down.y):
                    continue

                idx = random.choice(eligible)
                monster = create_monster(idx, Position(x, y))
                dungeon.monsters.append(monster)
                break

    # Spawn boss on boss levels
    if level_num in BOSS_LEVELS:
        boss_rooms = [r for r in dungeon.rooms if r.is_boss_room]
        if boss_rooms:
            room = boss_rooms[0]
        elif dungeon.rooms:
            room = max(dungeon.rooms, key=lambda r: r.width * r.height)
        else:
            return

        boss = create_boss(level_num, room.center.copy())
        dungeon.monsters.append(boss)
