"""Item classes for weapons, armor, consumables, and accessories."""
from __future__ import annotations
from enum import Enum, auto
from typing import Optional, List, TYPE_CHECKING
import random

from entities.entity import Entity, Position
from config import (
    COLOR_ITEM_WEAPON, COLOR_ITEM_ARMOR, COLOR_ITEM_POTION, COLOR_ITEM_SCROLL,
    RARITY_COMMON, RARITY_UNCOMMON, RARITY_RARE, RARITY_EPIC,
    ITEMS_PER_LEVEL_MIN, ITEMS_PER_LEVEL_MAX
)

if TYPE_CHECKING:
    from map_generation.dungeon_map import DungeonLevel


class ItemType(Enum):
    WEAPON = auto()
    ARMOR = auto()
    ACCESSORY = auto()
    CONSUMABLE = auto()


class Rarity(Enum):
    COMMON = "Common"
    UNCOMMON = "Uncommon"
    RARE = "Rare"
    EPIC = "Epic"


class Item(Entity):
    """Base item class."""

    def __init__(self, pos: Position, name: str, item_type: ItemType,
                 char: str = '?', color: int = 0, rarity: Rarity = Rarity.COMMON):
        super().__init__(pos, name, char, color)
        self.item_type = item_type
        self.rarity = rarity
        self.blocks_movement = False
        self.quantity: int = 1
        self.stackable: bool = False

    def get_description(self) -> str:
        """Get item description string."""
        return f"{self.name} ({self.rarity.value})"


class Weapon(Item):
    """Weapon item with damage dice."""

    def __init__(self, pos: Position, name: str, damage_dice: str,
                 bonus: int = 0, rarity: Rarity = Rarity.COMMON):
        super().__init__(pos, name, ItemType.WEAPON, ')', COLOR_ITEM_WEAPON, rarity)
        self.damage_dice = damage_dice
        self.bonus = bonus

    def get_description(self) -> str:
        bonus_str = f"+{self.bonus}" if self.bonus > 0 else ""
        return f"{self.name}{bonus_str} ({self.damage_dice}) [{self.rarity.value}]"


class Armor(Item):
    """Armor item with AC bonus."""

    def __init__(self, pos: Position, name: str, ac_bonus: int,
                 bonus: int = 0, rarity: Rarity = Rarity.COMMON):
        super().__init__(pos, name, ItemType.ARMOR, '[', COLOR_ITEM_ARMOR, rarity)
        self.ac_bonus = ac_bonus
        self.bonus = bonus

    @property
    def total_ac(self) -> int:
        return self.ac_bonus + self.bonus

    def get_description(self) -> str:
        bonus_str = f"+{self.bonus}" if self.bonus > 0 else ""
        return f"{self.name}{bonus_str} (AC+{self.total_ac}) [{self.rarity.value}]"


class Accessory(Item):
    """Accessory (ring/amulet) with stat bonuses."""

    def __init__(self, pos: Position, name: str, stat: str, bonus: int,
                 rarity: Rarity = Rarity.COMMON):
        super().__init__(pos, name, ItemType.ACCESSORY, '=', COLOR_ITEM_POTION, rarity)
        self.stat = stat  # "strength", "dexterity", "constitution"
        self.stat_bonus = bonus

    def get_description(self) -> str:
        return f"{self.name} (+{self.stat_bonus} {self.stat[:3].upper()}) [{self.rarity.value}]"


class Consumable(Item):
    """Consumable item (potions, scrolls)."""

    def __init__(self, pos: Position, name: str, effect: str, value: str,
                 char: str = '!', color: int = COLOR_ITEM_POTION,
                 rarity: Rarity = Rarity.COMMON):
        super().__init__(pos, name, ItemType.CONSUMABLE, char, color, rarity)
        self.effect = effect  # "heal", "greater_heal", "teleport", "mapping"
        self.value = value    # dice string or effect magnitude
        self.stackable = True


class Equipment:
    """Equipment slots for a character."""

    def __init__(self):
        self.weapon: Optional[Weapon] = None
        self.armor: Optional[Armor] = None
        self.accessory: Optional[Accessory] = None

    def get_weapon_bonus(self) -> int:
        return self.weapon.bonus if self.weapon else 0

    def get_weapon_damage_dice(self) -> str:
        return self.weapon.damage_dice if self.weapon else "1d3"

    def get_ac_bonus(self) -> int:
        ac = 0
        if self.armor:
            ac += self.armor.total_ac
        return ac

    def get_stat_bonus(self, stat: str) -> int:
        if self.accessory and self.accessory.stat == stat:
            return self.accessory.stat_bonus
        return 0


def create_starting_equipment(player) -> None:
    """Give player starting equipment."""
    sword = Weapon(Position(0, 0), "Sword", "1d6", 0, Rarity.COMMON)
    leather = Armor(Position(0, 0), "Leather Armor", 2, 0, Rarity.COMMON)
    potion = Consumable(Position(0, 0), "Health Potion", "heal", "2d6+2",
                        '!', COLOR_ITEM_POTION, Rarity.COMMON)

    player.equipment.weapon = sword
    player.equipment.armor = leather
    player.inventory.append(potion)


def _pick_rarity(level_num: int) -> Rarity:
    """Pick item rarity based on dungeon level."""
    # Higher levels have better loot
    bonus = level_num * 2
    weights = [
        max(1, RARITY_COMMON - bonus),
        RARITY_UNCOMMON + bonus // 2,
        RARITY_RARE + bonus // 3,
        RARITY_EPIC + bonus // 4
    ]
    return random.choices(
        [Rarity.COMMON, Rarity.UNCOMMON, Rarity.RARE, Rarity.EPIC],
        weights=weights
    )[0]


# Item templates
WEAPON_TEMPLATES = [
    ("Dagger", "1d4", 0),
    ("Sword", "1d6", 0),
    ("Longsword", "1d8", 0),
    ("Greatsword", "2d6", 0),
]

ARMOR_TEMPLATES = [
    ("Leather Armor", 2),
    ("Chainmail", 4),
    ("Plate Armor", 6),
]

ACCESSORY_TEMPLATES = [
    ("Ring of Strength", "strength"),
    ("Ring of Dexterity", "dexterity"),
    ("Ring of Constitution", "constitution"),
    ("Amulet of Strength", "strength"),
    ("Amulet of Dexterity", "dexterity"),
    ("Amulet of Constitution", "constitution"),
]


def generate_random_item(pos: Position, level_num: int) -> Item:
    """Generate a random item appropriate for the dungeon level."""
    rarity = _pick_rarity(level_num)

    # Magic bonus for uncommon+
    magic_bonus = 0
    if rarity == Rarity.UNCOMMON:
        magic_bonus = 1
    elif rarity == Rarity.RARE:
        magic_bonus = 2
    elif rarity == Rarity.EPIC:
        magic_bonus = 3

    item_type = random.choices(
        [ItemType.WEAPON, ItemType.ARMOR, ItemType.CONSUMABLE, ItemType.ACCESSORY],
        weights=[25, 20, 40, 15]
    )[0]

    if item_type == ItemType.WEAPON:
        # Higher level = access to better base weapons
        max_idx = min(len(WEAPON_TEMPLATES) - 1, level_num // 5)
        idx = random.randint(0, max_idx)
        name, dice, _ = WEAPON_TEMPLATES[idx]
        return Weapon(pos.copy(), name, dice, magic_bonus, rarity)

    elif item_type == ItemType.ARMOR:
        max_idx = min(len(ARMOR_TEMPLATES) - 1, level_num // 7)
        idx = random.randint(0, max_idx)
        name, ac = ARMOR_TEMPLATES[idx]
        return Armor(pos.copy(), name, ac, magic_bonus, rarity)

    elif item_type == ItemType.ACCESSORY:
        template = random.choice(ACCESSORY_TEMPLATES)
        name, stat = template
        bonus = max(1, magic_bonus) if magic_bonus > 0 else random.randint(1, 2)
        return Accessory(pos.copy(), name, stat, bonus, rarity)

    else:
        # Consumable
        if random.random() < 0.6:
            if level_num >= 10 and random.random() < 0.4:
                return Consumable(pos.copy(), "Greater Health Potion", "greater_heal",
                                  "4d6+4", '!', COLOR_ITEM_POTION, Rarity.UNCOMMON)
            return Consumable(pos.copy(), "Health Potion", "heal", "2d6+2",
                              '!', COLOR_ITEM_POTION, Rarity.COMMON)
        else:
            scroll_type = random.choice([
                ("Scroll of Teleport", "teleport", "0"),
                ("Scroll of Mapping", "mapping", "0"),
            ])
            return Consumable(pos.copy(), scroll_type[0], scroll_type[1], scroll_type[2],
                              '?', COLOR_ITEM_SCROLL, Rarity.UNCOMMON)


def spawn_items_for_level(dungeon: DungeonLevel, level_num: int) -> None:
    """Spawn random items in rooms on a dungeon level."""
    num_items = random.randint(ITEMS_PER_LEVEL_MIN, ITEMS_PER_LEVEL_MAX)
    # More items on deeper levels
    num_items += level_num // 4

    for _ in range(num_items):
        if not dungeon.rooms:
            break
        room = random.choice(dungeon.rooms)
        x = random.randint(room.x + 1, max(room.x + 1, room.x2 - 2))
        y = random.randint(room.y + 1, max(room.y + 1, room.y2 - 2))

        if dungeon.is_passable(x, y):
            item = generate_random_item(Position(x, y), level_num)
            dungeon.items.append(item)
