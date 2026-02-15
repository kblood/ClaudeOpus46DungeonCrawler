"""JSON save/load system (initial implementation, to be replaced by SQLite)."""
from __future__ import annotations
import json
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game import Game

SAVE_FILE = "savegame.json"


def save_game_json(game: Game) -> bool:
    """Save game state to JSON file."""
    from entities.item import Weapon, Armor, Accessory, Consumable

    if not game.player or not game.current_map:
        return False

    player = game.player
    data = {
        "version": "1.0",
        "player": {
            "position": {"x": player.x, "y": player.y},
            "stats": {
                "hp": player.stats.hp,
                "max_hp": player.stats.max_hp,
                "strength": player.stats.strength,
                "dexterity": player.stats.dexterity,
                "constitution": player.stats.constitution,
                "ac": player.stats.ac,
                "level": player.stats.level,
                "xp": player.stats.xp,
            },
            "kills": player.kills,
            "max_level_reached": player.max_level_reached,
            "equipment": {
                "weapon": _serialize_item(player.equipment.weapon),
                "armor": _serialize_item(player.equipment.armor),
                "accessory": _serialize_item(player.equipment.accessory),
            },
            "inventory": [_serialize_item(item) for item in player.inventory],
        },
        "dungeon": {
            "current_level": game.current_level,
            "levels": {},
        },
        "game_state": {
            "turn_count": game.turn_count,
            "bosses_defeated": game.bosses_defeated,
        },
    }

    # Serialize dungeon levels
    for level_num, level in game.dungeon_levels.items():
        level_data = {
            "tiles": _serialize_tiles(level),
            "explored": _serialize_explored(level),
            "stairs_up": {"x": level.stairs_up.x, "y": level.stairs_up.y},
            "stairs_down": {"x": level.stairs_down.x, "y": level.stairs_down.y},
            "monsters": [_serialize_monster(m) for m in level.monsters if m.stats.is_alive],
            "items": [_serialize_ground_item(item) for item in level.items],
            "rooms": [{"x": r.x, "y": r.y, "w": r.width, "h": r.height,
                       "id": r.room_id, "boss": r.is_boss_room} for r in level.rooms],
        }
        data["dungeon"]["levels"][str(level_num)] = level_data

    try:
        with open(SAVE_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except (IOError, OSError):
        return False


def load_game_json(game: Game) -> bool:
    """Load game state from JSON file."""
    if not os.path.exists(SAVE_FILE):
        return False

    try:
        with open(SAVE_FILE, 'r') as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError, OSError):
        return False

    from entities.entity import Position, Stats
    from entities.player import Player
    from entities.monster import Monster
    from entities.item import (Weapon, Armor, Accessory, Consumable, Equipment,
                                Rarity, ItemType)
    from map_generation.dungeon_map import DungeonLevel, Room
    from map_generation.tile import TileType
    from utils.message_log import MessageLog

    # Restore player
    pd = data["player"]
    stats = Stats(
        hp=pd["stats"]["hp"],
        max_hp=pd["stats"]["max_hp"],
        strength=pd["stats"]["strength"],
        dexterity=pd["stats"]["dexterity"],
        constitution=pd["stats"]["constitution"],
        ac=pd["stats"]["ac"],
        level=pd["stats"]["level"],
        xp=pd["stats"]["xp"],
    )
    player = Player(Position(pd["position"]["x"], pd["position"]["y"]), stats)
    player.kills = pd.get("kills", 0)
    player.max_level_reached = pd.get("max_level_reached", 1)

    # Restore equipment
    eq = pd["equipment"]
    player.equipment.weapon = _deserialize_weapon(eq.get("weapon"))
    player.equipment.armor = _deserialize_armor(eq.get("armor"))
    player.equipment.accessory = _deserialize_accessory(eq.get("accessory"))

    # Restore inventory
    for item_data in pd.get("inventory", []):
        item = _deserialize_item(item_data)
        if item:
            player.inventory.append(item)

    game.player = player
    game.current_level = data["dungeon"]["current_level"]
    game.turn_count = data["game_state"]["turn_count"]
    game.bosses_defeated = data["game_state"].get("bosses_defeated", [])
    game.message_log = MessageLog()

    # Restore dungeon levels
    game.dungeon_levels = {}
    for level_str, level_data in data["dungeon"]["levels"].items():
        level_num = int(level_str)
        level = DungeonLevel(level_num=level_num)

        # Restore tiles
        _deserialize_tiles(level, level_data["tiles"])

        # Restore explored
        _deserialize_explored(level, level_data["explored"])

        # Restore stairs
        su = level_data["stairs_up"]
        sd = level_data["stairs_down"]
        level.stairs_up = Position(su["x"], su["y"])
        level.stairs_down = Position(sd["x"], sd["y"])

        # Restore rooms
        for rd in level_data.get("rooms", []):
            room = Room(rd["x"], rd["y"], rd["w"], rd["h"], rd.get("id", 0))
            room.is_boss_room = rd.get("boss", False)
            level.rooms.append(room)

        # Restore monsters
        for md in level_data.get("monsters", []):
            monster = _deserialize_monster(md)
            if monster:
                level.monsters.append(monster)

        # Restore items on ground
        for item_data in level_data.get("items", []):
            item = _deserialize_item(item_data)
            if item:
                level.items.append(item)

        game.dungeon_levels[level_num] = level

    game.fov_recompute = True
    return True


def _serialize_item(item) -> dict | None:
    """Serialize an item to a dictionary."""
    if item is None:
        return None

    from entities.item import Weapon, Armor, Accessory, Consumable

    data = {
        "name": item.name,
        "rarity": item.rarity.value,
        "quantity": item.quantity,
    }

    if isinstance(item, Weapon):
        data["type"] = "weapon"
        data["damage_dice"] = item.damage_dice
        data["bonus"] = item.bonus
    elif isinstance(item, Armor):
        data["type"] = "armor"
        data["ac_bonus"] = item.ac_bonus
        data["bonus"] = item.bonus
    elif isinstance(item, Accessory):
        data["type"] = "accessory"
        data["stat"] = item.stat
        data["stat_bonus"] = item.stat_bonus
    elif isinstance(item, Consumable):
        data["type"] = "consumable"
        data["effect"] = item.effect
        data["value"] = item.value
        data["char"] = item.char

    return data


def _serialize_ground_item(item) -> dict:
    """Serialize an item on the ground (includes position)."""
    data = _serialize_item(item)
    if data:
        data["x"] = item.x
        data["y"] = item.y
    return data


def _serialize_monster(monster) -> dict:
    """Serialize a monster."""
    return {
        "name": monster.name,
        "char": monster.char,
        "x": monster.x,
        "y": monster.y,
        "hp": monster.stats.hp,
        "max_hp": monster.stats.max_hp,
        "strength": monster.stats.strength,
        "dexterity": monster.stats.dexterity,
        "constitution": monster.stats.constitution,
        "ac": monster.stats.ac,
        "damage_dice": monster.damage_dice,
        "xp_value": monster.xp_value,
        "is_boss": monster.is_boss,
    }


def _serialize_tiles(level) -> list:
    """Serialize tile grid as compact list."""
    result = []
    for row in level.tiles:
        row_data = []
        for tile in row:
            row_data.append(tile.tile_type.value)
        result.append(row_data)
    return result


def _serialize_explored(level) -> list:
    """Serialize explored grid."""
    return level.explored


def _deserialize_tiles(level, tiles_data: list) -> None:
    """Restore tiles from serialized data."""
    from map_generation.tile import TileType
    for y, row in enumerate(tiles_data):
        for x, val in enumerate(row):
            if level.in_bounds(x, y):
                level.tiles[y][x].set_type(TileType(val))


def _deserialize_explored(level, explored_data: list) -> None:
    """Restore explored grid."""
    for y, row in enumerate(explored_data):
        for x, val in enumerate(row):
            if y < len(level.explored) and x < len(level.explored[0]):
                level.explored[y][x] = val


def _deserialize_item(data: dict | None):
    """Deserialize an item from dictionary."""
    if data is None:
        return None

    from entities.entity import Position
    from entities.item import Weapon, Armor, Accessory, Consumable, Rarity
    from config import COLOR_ITEM_WEAPON, COLOR_ITEM_ARMOR, COLOR_ITEM_POTION, COLOR_ITEM_SCROLL

    pos = Position(data.get("x", 0), data.get("y", 0))
    rarity = Rarity(data.get("rarity", "Common"))
    item_type = data.get("type", "consumable")

    if item_type == "weapon":
        item = Weapon(pos, data["name"], data["damage_dice"],
                      data.get("bonus", 0), rarity)
    elif item_type == "armor":
        item = Armor(pos, data["name"], data["ac_bonus"],
                     data.get("bonus", 0), rarity)
    elif item_type == "accessory":
        item = Accessory(pos, data["name"], data["stat"],
                         data["stat_bonus"], rarity)
    elif item_type == "consumable":
        char = data.get("char", "!")
        color = COLOR_ITEM_SCROLL if char == "?" else COLOR_ITEM_POTION
        item = Consumable(pos, data["name"], data["effect"],
                          data["value"], char, color, rarity)
    else:
        return None

    item.quantity = data.get("quantity", 1)
    return item


def _deserialize_weapon(data: dict | None):
    """Deserialize a weapon."""
    if data is None:
        return None
    return _deserialize_item(data)


def _deserialize_armor(data: dict | None):
    """Deserialize armor."""
    if data is None:
        return None
    return _deserialize_item(data)


def _deserialize_accessory(data: dict | None):
    """Deserialize accessory."""
    if data is None:
        return None
    return _deserialize_item(data)


def _deserialize_monster(data: dict):
    """Deserialize a monster."""
    from entities.entity import Position, Stats
    from entities.monster import Monster
    from config import COLOR_MONSTER, COLOR_BOSS

    stats = Stats(
        hp=data["hp"],
        max_hp=data["max_hp"],
        strength=data["strength"],
        dexterity=data["dexterity"],
        constitution=data["constitution"],
        ac=data["ac"],
    )
    color = COLOR_BOSS if data.get("is_boss", False) else COLOR_MONSTER
    monster = Monster(
        Position(data["x"], data["y"]),
        data["name"], data["char"], stats,
        data["damage_dice"], data["xp_value"],
        color, data.get("is_boss", False)
    )
    return monster
