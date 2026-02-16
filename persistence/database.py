"""SQLite save/load system for game persistence."""
from __future__ import annotations
import sqlite3
import json
import os
from typing import Optional, TYPE_CHECKING

from config import SAVE_DB_PATH, SAVE_VERSION

if TYPE_CHECKING:
    from game import Game


def _get_connection(db_path: str = SAVE_DB_PATH) -> sqlite3.Connection:
    """Get a database connection, creating schema if needed."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    _init_schema(conn)
    return conn


def _init_schema(conn: sqlite3.Connection) -> None:
    """Initialize database schema."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS game_state (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            version TEXT NOT NULL,
            turn_count INTEGER NOT NULL,
            current_dungeon_level INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_saved TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS player (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id INTEGER NOT NULL,
            position_x INTEGER NOT NULL,
            position_y INTEGER NOT NULL,
            dungeon_level INTEGER NOT NULL,
            hp INTEGER NOT NULL,
            max_hp INTEGER NOT NULL,
            str INTEGER NOT NULL,
            dex INTEGER NOT NULL,
            con INTEGER NOT NULL,
            ac INTEGER NOT NULL,
            level INTEGER NOT NULL,
            xp INTEGER NOT NULL,
            kills INTEGER NOT NULL DEFAULT 0,
            max_level_reached INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (game_id) REFERENCES game_state(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS equipment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            weapon_name TEXT,
            weapon_damage TEXT,
            weapon_bonus INTEGER DEFAULT 0,
            weapon_rarity TEXT,
            armor_name TEXT,
            armor_ac_bonus INTEGER DEFAULT 0,
            armor_bonus INTEGER DEFAULT 0,
            armor_rarity TEXT,
            accessory_name TEXT,
            accessory_stat TEXT,
            accessory_bonus INTEGER DEFAULT 0,
            accessory_rarity TEXT,
            FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            item_type TEXT NOT NULL,
            item_name TEXT NOT NULL,
            item_data TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            slot_index INTEGER NOT NULL,
            FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS dungeon_levels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id INTEGER NOT NULL,
            level_number INTEGER NOT NULL,
            tiles_data TEXT NOT NULL,
            explored_data TEXT NOT NULL,
            stairs_up_x INTEGER NOT NULL,
            stairs_up_y INTEGER NOT NULL,
            stairs_down_x INTEGER NOT NULL,
            stairs_down_y INTEGER NOT NULL,
            rooms_data TEXT NOT NULL,
            FOREIGN KEY (game_id) REFERENCES game_state(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS monsters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level_id INTEGER NOT NULL,
            monster_type TEXT NOT NULL,
            monster_char TEXT NOT NULL,
            position_x INTEGER NOT NULL,
            position_y INTEGER NOT NULL,
            hp INTEGER NOT NULL,
            max_hp INTEGER NOT NULL,
            str INTEGER NOT NULL,
            dex INTEGER NOT NULL,
            con INTEGER NOT NULL,
            ac INTEGER NOT NULL,
            damage_dice TEXT NOT NULL,
            xp_value INTEGER NOT NULL,
            is_boss INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (level_id) REFERENCES dungeon_levels(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level_id INTEGER NOT NULL,
            item_type TEXT NOT NULL,
            item_name TEXT NOT NULL,
            item_data TEXT NOT NULL,
            position_x INTEGER NOT NULL,
            position_y INTEGER NOT NULL,
            FOREIGN KEY (level_id) REFERENCES dungeon_levels(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS bosses_defeated (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id INTEGER NOT NULL,
            boss_name TEXT NOT NULL,
            FOREIGN KEY (game_id) REFERENCES game_state(id) ON DELETE CASCADE
        );
    """)


def save_game_sqlite(game: Game, db_path: str = SAVE_DB_PATH) -> bool:
    """Save game state to SQLite database."""
    if not game.player or not game.current_map:
        return False

    try:
        conn = _get_connection(db_path)
        cursor = conn.cursor()

        # Clear any existing save (single save slot)
        cursor.execute("DELETE FROM game_state")

        # Save game state
        cursor.execute("""
            INSERT INTO game_state (version, turn_count, current_dungeon_level, last_saved)
            VALUES (?, ?, ?, datetime('now'))
        """, (SAVE_VERSION, game.turn_count, game.current_level))
        game_id = cursor.lastrowid

        # Save player
        player = game.player
        cursor.execute("""
            INSERT INTO player (game_id, position_x, position_y, dungeon_level,
                               hp, max_hp, str, dex, con, ac, level, xp, kills, max_level_reached)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (game_id, player.x, player.y, game.current_level,
              player.stats.hp, player.stats.max_hp,
              player.stats.strength, player.stats.dexterity, player.stats.constitution,
              player.stats.ac, player.stats.level, player.stats.xp,
              player.kills, player.max_level_reached))
        player_id = cursor.lastrowid

        # Save equipment
        eq = player.equipment
        cursor.execute("""
            INSERT INTO equipment (player_id,
                                  weapon_name, weapon_damage, weapon_bonus, weapon_rarity,
                                  armor_name, armor_ac_bonus, armor_bonus, armor_rarity,
                                  accessory_name, accessory_stat, accessory_bonus, accessory_rarity)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            player_id,
            eq.weapon.name if eq.weapon else None,
            eq.weapon.damage_dice if eq.weapon else None,
            eq.weapon.bonus if eq.weapon else 0,
            eq.weapon.rarity.value if eq.weapon else None,
            eq.armor.name if eq.armor else None,
            eq.armor.ac_bonus if eq.armor else 0,
            eq.armor.bonus if eq.armor else 0,
            eq.armor.rarity.value if eq.armor else None,
            eq.accessory.name if eq.accessory else None,
            eq.accessory.stat if eq.accessory else None,
            eq.accessory.stat_bonus if eq.accessory else 0,
            eq.accessory.rarity.value if eq.accessory else None,
        ))

        # Save inventory
        for idx, item in enumerate(player.inventory):
            item_data = _serialize_item_data(item)
            cursor.execute("""
                INSERT INTO inventory (player_id, item_type, item_name, item_data, quantity, slot_index)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (player_id, _get_item_type_str(item), item.name,
                  json.dumps(item_data), item.quantity, idx))

        # Save dungeon levels
        for level_num, level in game.dungeon_levels.items():
            # Compact tile storage: list of tile type values
            tiles = [[t.tile_type.value for t in row] for row in level.tiles]
            explored = level.explored
            rooms = [{"x": r.x, "y": r.y, "w": r.width, "h": r.height,
                      "id": r.room_id, "boss": r.is_boss_room} for r in level.rooms]

            cursor.execute("""
                INSERT INTO dungeon_levels (game_id, level_number, tiles_data, explored_data,
                                           stairs_up_x, stairs_up_y, stairs_down_x, stairs_down_y,
                                           rooms_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (game_id, level_num,
                  json.dumps(tiles), json.dumps(explored),
                  level.stairs_up.x, level.stairs_up.y,
                  level.stairs_down.x, level.stairs_down.y,
                  json.dumps(rooms)))
            level_id = cursor.lastrowid

            # Save monsters on this level
            for monster in level.monsters:
                if monster.stats.is_alive:
                    cursor.execute("""
                        INSERT INTO monsters (level_id, monster_type, monster_char,
                                            position_x, position_y, hp, max_hp,
                                            str, dex, con, ac, damage_dice, xp_value, is_boss)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (level_id, monster.name, monster.char,
                          monster.x, monster.y,
                          monster.stats.hp, monster.stats.max_hp,
                          monster.stats.strength, monster.stats.dexterity,
                          monster.stats.constitution, monster.stats.ac,
                          monster.damage_dice, monster.xp_value,
                          1 if monster.is_boss else 0))

            # Save items on ground
            for item in level.items:
                item_data = _serialize_item_data(item)
                cursor.execute("""
                    INSERT INTO items (level_id, item_type, item_name, item_data,
                                     position_x, position_y)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (level_id, _get_item_type_str(item), item.name,
                      json.dumps(item_data), item.x, item.y))

        # Save bosses defeated
        for boss_name in game.bosses_defeated:
            cursor.execute("""
                INSERT INTO bosses_defeated (game_id, boss_name) VALUES (?, ?)
            """, (game_id, boss_name))

        conn.commit()
        conn.close()
        return True

    except (sqlite3.Error, Exception) as e:
        if game.message_log:
            game.message_log.add(f"Save error: {e}", "red")
        return False


def load_game_sqlite(game: Game, db_path: str = SAVE_DB_PATH) -> bool:
    """Load game state from SQLite database."""
    if not os.path.exists(db_path):
        return False

    try:
        conn = _get_connection(db_path)
        cursor = conn.cursor()

        # Load game state
        cursor.execute("SELECT id, turn_count, current_dungeon_level FROM game_state ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        if not row:
            conn.close()
            return False

        game_id, turn_count, current_level = row

        # Load player
        cursor.execute("""
            SELECT position_x, position_y, hp, max_hp, str, dex, con, ac,
                   level, xp, kills, max_level_reached
            FROM player WHERE game_id = ?
        """, (game_id,))
        prow = cursor.fetchone()
        if not prow:
            conn.close()
            return False

        from entities.entity import Position, Stats
        from entities.player import Player
        from utils.message_log import MessageLog

        stats = Stats(
            hp=prow[2], max_hp=prow[3],
            strength=prow[4], dexterity=prow[5], constitution=prow[6],
            ac=prow[7], level=prow[8], xp=prow[9]
        )
        player = Player(Position(prow[0], prow[1]), stats)
        player.kills = prow[10]
        player.max_level_reached = prow[11]

        # Load equipment
        cursor.execute("SELECT id FROM player WHERE game_id = ?", (game_id,))
        player_id = cursor.fetchone()[0]

        cursor.execute("""
            SELECT weapon_name, weapon_damage, weapon_bonus, weapon_rarity,
                   armor_name, armor_ac_bonus, armor_bonus, armor_rarity,
                   accessory_name, accessory_stat, accessory_bonus, accessory_rarity
            FROM equipment WHERE player_id = ?
        """, (player_id,))
        erow = cursor.fetchone()
        if erow:
            from entities.item import Weapon, Armor, Accessory, Rarity
            pos = Position(0, 0)
            if erow[0]:  # weapon name
                rarity = Rarity(erow[3]) if erow[3] else Rarity.COMMON
                player.equipment.weapon = Weapon(pos, erow[0], erow[1], erow[2], rarity)
            if erow[4]:  # armor name
                rarity = Rarity(erow[7]) if erow[7] else Rarity.COMMON
                player.equipment.armor = Armor(pos, erow[4], erow[5], erow[6], rarity)
            if erow[8]:  # accessory name
                rarity = Rarity(erow[11]) if erow[11] else Rarity.COMMON
                player.equipment.accessory = Accessory(pos, erow[8], erow[9], erow[10], rarity)

        # Load inventory
        cursor.execute("""
            SELECT item_type, item_name, item_data, quantity
            FROM inventory WHERE player_id = ? ORDER BY slot_index
        """, (player_id,))
        for irow in cursor.fetchall():
            item = _deserialize_item_from_db(irow[0], irow[1], json.loads(irow[2]), irow[3])
            if item:
                player.inventory.append(item)

        game.player = player
        game.current_level = current_level
        game.turn_count = turn_count
        game.message_log = MessageLog()

        # Load bosses defeated
        cursor.execute("SELECT boss_name FROM bosses_defeated WHERE game_id = ?", (game_id,))
        game.bosses_defeated = [row[0] for row in cursor.fetchall()]

        # Load dungeon levels
        game.dungeon_levels = {}
        cursor.execute("""
            SELECT id, level_number, tiles_data, explored_data,
                   stairs_up_x, stairs_up_y, stairs_down_x, stairs_down_y, rooms_data
            FROM dungeon_levels WHERE game_id = ?
        """, (game_id,))

        for lrow in cursor.fetchall():
            level_id = lrow[0]
            level_num = lrow[1]

            from map_generation.dungeon_map import DungeonLevel, Room
            from map_generation.tile import TileType

            level = DungeonLevel(level_num=level_num)

            # Restore tiles
            tiles_data = json.loads(lrow[2])
            for y, row in enumerate(tiles_data):
                for x, val in enumerate(row):
                    if level.in_bounds(x, y):
                        level.tiles[y][x].set_type(TileType(val))

            # Restore explored
            explored_data = json.loads(lrow[3])
            for y, row in enumerate(explored_data):
                for x, val in enumerate(row):
                    if y < len(level.explored) and x < len(level.explored[0]):
                        level.explored[y][x] = val

            # Restore stairs
            level.stairs_up = Position(lrow[4], lrow[5])
            level.stairs_down = Position(lrow[6], lrow[7])

            # Restore rooms
            rooms_data = json.loads(lrow[8])
            for rd in rooms_data:
                room = Room(rd["x"], rd["y"], rd["w"], rd["h"], rd.get("id", 0))
                room.is_boss_room = rd.get("boss", False)
                level.rooms.append(room)

            # Load monsters
            cursor.execute("""
                SELECT monster_type, monster_char, position_x, position_y,
                       hp, max_hp, str, dex, con, ac, damage_dice, xp_value, is_boss
                FROM monsters WHERE level_id = ?
            """, (level_id,))

            from entities.monster import Monster
            from config import COLOR_MONSTER, COLOR_BOSS

            for mrow in cursor.fetchall():
                m_stats = Stats(
                    hp=mrow[4], max_hp=mrow[5],
                    strength=mrow[6], dexterity=mrow[7],
                    constitution=mrow[8], ac=mrow[9]
                )
                is_boss = bool(mrow[12])
                color = COLOR_BOSS if is_boss else COLOR_MONSTER
                monster = Monster(
                    Position(mrow[2], mrow[3]),
                    mrow[0], mrow[1], m_stats,
                    mrow[10], mrow[11], color, is_boss
                )
                level.monsters.append(monster)

            # Load ground items
            cursor.execute("""
                SELECT item_type, item_name, item_data, position_x, position_y
                FROM items WHERE level_id = ?
            """, (level_id,))

            for irow in cursor.fetchall():
                item = _deserialize_item_from_db(
                    irow[0], irow[1], json.loads(irow[2]), 1,
                    Position(irow[3], irow[4])
                )
                if item:
                    level.items.append(item)

            game.dungeon_levels[level_num] = level

        conn.close()
        game.fov_recompute = True
        return True

    except (sqlite3.Error, Exception) as e:
        if game.message_log:
            game.message_log.add(f"Load error: {e}", "red")
        return False


def _get_item_type_str(item) -> str:
    """Get string type identifier for an item."""
    from entities.item import Weapon, Armor, Accessory, Consumable
    if isinstance(item, Weapon):
        return "weapon"
    elif isinstance(item, Armor):
        return "armor"
    elif isinstance(item, Accessory):
        return "accessory"
    elif isinstance(item, Consumable):
        return "consumable"
    return "unknown"


def _serialize_item_data(item) -> dict:
    """Serialize item-specific data to dict for JSON storage."""
    from entities.item import Weapon, Armor, Accessory, Consumable

    data = {"rarity": item.rarity.value}

    if isinstance(item, Weapon):
        data["damage_dice"] = item.damage_dice
        data["bonus"] = item.bonus
    elif isinstance(item, Armor):
        data["ac_bonus"] = item.ac_bonus
        data["bonus"] = item.bonus
    elif isinstance(item, Accessory):
        data["stat"] = item.stat
        data["stat_bonus"] = item.stat_bonus
    elif isinstance(item, Consumable):
        data["effect"] = item.effect
        data["value"] = item.value
        data["char"] = item.char

    return data


def _deserialize_item_from_db(item_type: str, item_name: str, item_data: dict,
                               quantity: int, pos: Optional['Position'] = None):
    """Deserialize an item from database fields."""
    from entities.entity import Position
    from entities.item import Weapon, Armor, Accessory, Consumable, Rarity
    from config import COLOR_ITEM_POTION, COLOR_ITEM_SCROLL

    if pos is None:
        pos = Position(0, 0)
    rarity = Rarity(item_data.get("rarity", "Common"))

    if item_type == "weapon":
        item = Weapon(pos, item_name, item_data["damage_dice"],
                      item_data.get("bonus", 0), rarity)
    elif item_type == "armor":
        item = Armor(pos, item_name, item_data["ac_bonus"],
                     item_data.get("bonus", 0), rarity)
    elif item_type == "accessory":
        item = Accessory(pos, item_name, item_data["stat"],
                         item_data["stat_bonus"], rarity)
    elif item_type == "consumable":
        char = item_data.get("char", "!")
        color = COLOR_ITEM_SCROLL if char == "?" else COLOR_ITEM_POTION
        item = Consumable(pos, item_name, item_data["effect"],
                          item_data["value"], char, color, rarity)
    else:
        return None

    item.quantity = quantity
    return item
