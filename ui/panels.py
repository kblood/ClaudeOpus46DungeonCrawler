"""Individual panel renderers for the game UI."""
from __future__ import annotations
import curses
from typing import TYPE_CHECKING

from map_generation.tile import TileType
from config import (
    COLOR_PLAYER, COLOR_MONSTER, COLOR_BOSS, COLOR_ITEM_WEAPON,
    COLOR_ITEM_ARMOR, COLOR_ITEM_POTION, COLOR_ITEM_SCROLL,
    COLOR_WALL, COLOR_FLOOR, COLOR_STAIRS, COLOR_UI_BORDER,
    COLOR_HP_HIGH, COLOR_HP_MED, COLOR_HP_LOW, COLOR_EXPLORED,
    COLOR_TITLE, COLOR_XP_BAR, xp_for_level
)

if TYPE_CHECKING:
    from game import Game


def _safe_addstr(win, y: int, x: int, text: str, attr: int = 0) -> None:
    """Safely add string to curses window, ignoring errors."""
    try:
        max_y, max_x = win.getmaxyx()
        if y < 0 or y >= max_y or x < 0 or x >= max_x:
            return
        # Truncate if needed
        available = max_x - x
        if available <= 0:
            return
        win.addnstr(y, x, text, available, attr)
    except curses.error:
        pass


def _safe_addch(win, y: int, x: int, ch, attr: int = 0) -> None:
    """Safely add character to curses window."""
    try:
        max_y, max_x = win.getmaxyx()
        if y < 0 or y >= max_y or x < 0 or x >= max_x:
            return
        if y == max_y - 1 and x == max_x - 1:
            return  # Skip bottom-right corner
        win.addch(y, x, ch, attr)
    except curses.error:
        pass


def render_map_panel(win, game: Game, start_x: int, start_y: int,
                     width: int, height: int) -> None:
    """Render the map panel showing the dungeon."""
    if not game.player or not game.current_map:
        return

    dungeon = game.current_map
    player = game.player

    # Calculate camera offset to center on player
    cam_x = player.x - width // 2
    cam_y = player.y - height // 2

    for screen_y in range(height):
        for screen_x in range(width):
            map_x = cam_x + screen_x
            map_y = cam_y + screen_y
            draw_y = start_y + screen_y
            draw_x = start_x + screen_x

            if not dungeon.in_bounds(map_x, map_y):
                _safe_addch(win, draw_y, draw_x, ' ')
                continue

            tile = dungeon.tiles[map_y][map_x]
            in_fov = (map_x, map_y) in game.visible_tiles

            if in_fov:
                # Check for entities
                # Player
                if map_x == player.x and map_y == player.y:
                    _safe_addch(win, draw_y, draw_x, '@',
                                curses.color_pair(COLOR_PLAYER) | curses.A_BOLD)
                    continue

                # Monsters
                monster = dungeon.get_monster_at(map_x, map_y)
                if monster:
                    color = COLOR_BOSS if monster.is_boss else COLOR_MONSTER
                    attr = curses.color_pair(color)
                    if monster.is_boss:
                        attr |= curses.A_BOLD
                    _safe_addch(win, draw_y, draw_x, monster.char, attr)
                    continue

                # Items
                items = dungeon.get_items_at(map_x, map_y)
                if items:
                    item = items[0]
                    _safe_addch(win, draw_y, draw_x, item.char,
                                curses.color_pair(item.color))
                    continue

                # Terrain
                _render_tile(win, draw_y, draw_x, tile, True)

            elif dungeon.explored[map_y][map_x]:
                # Explored but not visible - dim
                _render_tile(win, draw_y, draw_x, tile, False)
            else:
                _safe_addch(win, draw_y, draw_x, ' ')


def _render_tile(win, y: int, x: int, tile, visible: bool) -> None:
    """Render a single tile."""
    if visible:
        if tile.tile_type == TileType.WALL:
            _safe_addch(win, y, x, '#', curses.color_pair(COLOR_WALL))
        elif tile.tile_type in (TileType.FLOOR, TileType.CORRIDOR):
            _safe_addch(win, y, x, '.', curses.color_pair(COLOR_FLOOR) | curses.A_DIM)
        elif tile.tile_type == TileType.DOOR:
            _safe_addch(win, y, x, '+', curses.color_pair(COLOR_WALL) | curses.A_BOLD)
        elif tile.tile_type == TileType.STAIRS_UP:
            _safe_addch(win, y, x, '<', curses.color_pair(COLOR_STAIRS) | curses.A_BOLD)
        elif tile.tile_type == TileType.STAIRS_DOWN:
            _safe_addch(win, y, x, '>', curses.color_pair(COLOR_STAIRS) | curses.A_BOLD)
    else:
        # Explored but not visible - show dim
        if tile.tile_type == TileType.WALL:
            _safe_addch(win, y, x, '#', curses.color_pair(COLOR_EXPLORED) | curses.A_DIM)
        elif tile.tile_type in (TileType.FLOOR, TileType.CORRIDOR):
            _safe_addch(win, y, x, '.', curses.color_pair(COLOR_EXPLORED) | curses.A_DIM)
        elif tile.tile_type == TileType.STAIRS_UP:
            _safe_addch(win, y, x, '<', curses.color_pair(COLOR_EXPLORED) | curses.A_DIM)
        elif tile.tile_type == TileType.STAIRS_DOWN:
            _safe_addch(win, y, x, '>', curses.color_pair(COLOR_EXPLORED) | curses.A_DIM)
        elif tile.tile_type == TileType.DOOR:
            _safe_addch(win, y, x, '+', curses.color_pair(COLOR_EXPLORED) | curses.A_DIM)


def render_stats_panel(win, game: Game, start_x: int, start_y: int,
                       width: int, height: int) -> None:
    """Render the stats panel."""
    if not game.player:
        return

    player = game.player
    stats = player.stats

    # Border
    _safe_addstr(win, start_y, start_x, "+" + "-" * (width - 2) + "+",
                 curses.color_pair(COLOR_UI_BORDER))
    for y in range(start_y + 1, start_y + height - 1):
        _safe_addch(win, y, start_x, '|', curses.color_pair(COLOR_UI_BORDER))
        _safe_addch(win, y, start_x + width - 1, '|', curses.color_pair(COLOR_UI_BORDER))
    _safe_addstr(win, start_y + height - 1, start_x, "+" + "-" * (width - 2) + "+",
                 curses.color_pair(COLOR_UI_BORDER))

    x = start_x + 1
    y = start_y + 1
    w = width - 2

    _safe_addstr(win, y, x, "  Adventurer".center(w)[:w], curses.A_BOLD)
    y += 1
    _safe_addstr(win, y, x, f" Lv:{stats.level:2d}  XP:{stats.xp}"[:w])
    y += 1

    # HP bar
    hp_ratio = stats.hp / max(1, stats.max_hp)
    bar_len = max(1, w - 8)
    filled = int(hp_ratio * bar_len)

    if hp_ratio > 0.6:
        hp_color = COLOR_HP_HIGH
    elif hp_ratio > 0.3:
        hp_color = COLOR_HP_MED
    else:
        hp_color = COLOR_HP_LOW

    hp_text = f" HP:{stats.hp:3d}/{stats.max_hp:<3d}"
    _safe_addstr(win, y, x, hp_text[:w])
    y += 1

    bar = "#" * filled + "." * (bar_len - filled)
    _safe_addstr(win, y, x, f" [{bar}]"[:w], curses.color_pair(hp_color))
    y += 2

    # Stats
    str_mod = (player.effective_strength - 10) // 2
    dex_mod = (player.effective_dexterity - 10) // 2
    con_mod = (player.effective_constitution - 10) // 2

    _safe_addstr(win, y, x, f" STR: {player.effective_strength:2d} ({str_mod:+d})"[:w])
    y += 1
    _safe_addstr(win, y, x, f" DEX: {player.effective_dexterity:2d} ({dex_mod:+d})"[:w])
    y += 1
    _safe_addstr(win, y, x, f" CON: {player.effective_constitution:2d} ({con_mod:+d})"[:w])
    y += 1
    _safe_addstr(win, y, x, f" AC:  {player.ac:2d}"[:w])
    y += 2

    # Equipment
    weapon_name = player.equipment.weapon.name if player.equipment.weapon else "None"
    armor_name = player.equipment.armor.name if player.equipment.armor else "None"
    acc_name = player.equipment.accessory.name if player.equipment.accessory else "None"

    _safe_addstr(win, y, x, f" Wpn: {weapon_name}"[:w],
                 curses.color_pair(COLOR_ITEM_WEAPON))
    y += 1
    _safe_addstr(win, y, x, f" Arm: {armor_name}"[:w],
                 curses.color_pair(COLOR_ITEM_ARMOR))
    y += 1
    _safe_addstr(win, y, x, f" Acc: {acc_name}"[:w])
    y += 2

    _safe_addstr(win, y, x, f" Kills: {player.kills}"[:w])
    y += 1
    _safe_addstr(win, y, x, f" Dlvl: {game.current_level}/20"[:w])


def render_inventory_panel(win, game: Game, start_x: int, start_y: int,
                           width: int, height: int) -> None:
    """Render the inventory summary panel."""
    if not game.player:
        return

    player = game.player

    # Border
    _safe_addstr(win, start_y, start_x, "+" + "-" * (width - 2) + "+",
                 curses.color_pair(COLOR_UI_BORDER))
    for y in range(start_y + 1, start_y + height - 1):
        _safe_addch(win, y, start_x, '|', curses.color_pair(COLOR_UI_BORDER))
        _safe_addch(win, y, start_x + width - 1, '|', curses.color_pair(COLOR_UI_BORDER))
    if start_y + height - 1 < win.getmaxyx()[0]:
        _safe_addstr(win, start_y + height - 1, start_x, "+" + "-" * (width - 2) + "+",
                     curses.color_pair(COLOR_UI_BORDER))

    x = start_x + 1
    y = start_y + 1
    w = width - 2

    _safe_addstr(win, y, x, " Inventory".center(w)[:w], curses.A_BOLD)
    y += 1

    for i, item in enumerate(player.inventory):
        if y >= start_y + height - 2:
            break
        letter = chr(ord('a') + i)
        qty = f"x{item.quantity}" if item.quantity > 1 else ""
        text = f" {letter}) {item.name}{qty}"
        _safe_addstr(win, y, x, text[:w], curses.color_pair(item.color))
        y += 1

    # Show slot count
    y = start_y + height - 2
    slot_text = f" ({len(player.inventory)}/20 slots)"
    _safe_addstr(win, y, x, slot_text[:w])


def render_message_panel(win, game: Game, start_x: int, start_y: int,
                         width: int, height: int) -> None:
    """Render the message log panel."""
    if not game.message_log:
        return

    # Border
    _safe_addstr(win, start_y, start_x, "+" + "-" * (width - 2) + "+",
                 curses.color_pair(COLOR_UI_BORDER))

    messages = game.message_log.get_recent(height - 2)
    y = start_y + 1

    color_map = {
        "white": 0,
        "red": COLOR_HP_LOW,
        "green": COLOR_HP_HIGH,
        "yellow": COLOR_ITEM_WEAPON,
        "cyan": COLOR_UI_BORDER,
        "blue": COLOR_ITEM_SCROLL,
    }

    for msg_text, msg_color in messages:
        if y >= start_y + height - 1:
            break
        color_idx = color_map.get(msg_color, 0)
        text = f" > {msg_text}"
        _safe_addstr(win, y, start_x + 1, text[:width - 2], curses.color_pair(color_idx))
        y += 1


def render_title_screen(win, max_x: int, max_y: int) -> None:
    """Render the title screen."""
    title = [
        "  ____                                      ____                    _           ",
        " |  _ \\ _   _ _ __   __ _  ___  ___  _ __  / ___|_ __ __ ___      _| | ___ _ __ ",
        " | | | | | | | '_ \\ / _` |/ _ \\/ _ \\| '_ \\| |   | '__/ _` \\ \\ /\\ / / |/ _ \\ '__|",
        " | |_| | |_| | | | | (_| |  __/ (_) | | | | |___| | | (_| |\\ V  V /| |  __/ |   ",
        " |____/ \\__,_|_| |_|\\__, |\\___|\\___/|_| |_|\\____|_|  \\__,_| \\_/\\_/ |_|\\___|_|   ",
        "                    |___/                                                        ",
    ]

    start_y = max(0, max_y // 2 - 8)
    for i, line in enumerate(title):
        _safe_addstr(win, start_y + i, max(0, (max_x - len(line)) // 2),
                     line, curses.color_pair(COLOR_TITLE) | curses.A_BOLD)

    y = start_y + len(title) + 2
    _safe_addstr(win, y, max(0, max_x // 2 - 15), "A Roguelike Adventure", curses.A_BOLD)
    y += 2
    _safe_addstr(win, y, max(0, max_x // 2 - 15), "[N] New Game")
    y += 1
    _safe_addstr(win, y, max(0, max_x // 2 - 15), "[L] Load Game")
    y += 1
    _safe_addstr(win, y, max(0, max_x // 2 - 15), "[Q] Quit")
    y += 2
    _safe_addstr(win, y, max(0, max_x // 2 - 20), "Descend 20 levels. Defeat 4 bosses. Survive.",
                 curses.A_DIM)


def render_game_over_screen(win, game: Game, max_x: int, max_y: int) -> None:
    """Render the game over screen with statistics."""
    y = max(0, max_y // 2 - 8)

    _safe_addstr(win, y, max(0, max_x // 2 - 10), "GAME OVER",
                 curses.color_pair(COLOR_HP_LOW) | curses.A_BOLD)
    y += 2
    _safe_addstr(win, y, max(0, max_x // 2 - 15), "You have perished in the dungeon.",
                 curses.color_pair(COLOR_HP_LOW))
    y += 2

    if game.player:
        stats = [
            f"Level Reached: {game.player.stats.level}",
            f"Dungeon Depth: {game.current_level}",
            f"Monsters Slain: {game.player.kills}",
            f"Turns Survived: {game.turn_count}",
            f"Bosses Defeated: {len(game.bosses_defeated)}",
        ]
        if game.bosses_defeated:
            stats.append(f"  ({', '.join(game.bosses_defeated)})")

        for stat in stats:
            _safe_addstr(win, y, max(0, max_x // 2 - 15), stat)
            y += 1

    y += 2
    _safe_addstr(win, y, max(0, max_x // 2 - 15), "[N] New Game")
    y += 1
    _safe_addstr(win, y, max(0, max_x // 2 - 15), "[Q] Quit")


def render_victory_screen(win, game: Game, max_x: int, max_y: int) -> None:
    """Render the victory screen."""
    y = max(0, max_y // 2 - 6)

    _safe_addstr(win, y, max(0, max_x // 2 - 10), "VICTORY!",
                 curses.color_pair(COLOR_ITEM_WEAPON) | curses.A_BOLD)
    y += 2
    _safe_addstr(win, y, max(0, max_x // 2 - 20), "You have conquered the dungeon!",
                 curses.color_pair(COLOR_ITEM_WEAPON))
    y += 1
    _safe_addstr(win, y, max(0, max_x // 2 - 20), "All bosses have been vanquished!",
                 curses.color_pair(COLOR_HP_HIGH))
    y += 2

    if game.player:
        stats = [
            f"Final Level: {game.player.stats.level}",
            f"Monsters Slain: {game.player.kills}",
            f"Turns Taken: {game.turn_count}",
            f"Bosses Defeated: {', '.join(game.bosses_defeated)}",
        ]
        for stat in stats:
            _safe_addstr(win, y, max(0, max_x // 2 - 15), stat)
            y += 1

    y += 2
    _safe_addstr(win, y, max(0, max_x // 2 - 15), "[N] New Game")
    y += 1
    _safe_addstr(win, y, max(0, max_x // 2 - 15), "[Q] Quit")


def render_help_screen(win, max_x: int, max_y: int) -> None:
    """Render the help screen."""
    y = 1
    _safe_addstr(win, y, 2, "CONTROLS", curses.A_BOLD | curses.color_pair(COLOR_TITLE))
    y += 2

    controls = [
        ("Arrow Keys / WASD", "Move character"),
        ("g", "Pick up item"),
        ("i", "Open inventory"),
        ("e", "Equip item (in inventory)"),
        ("u", "Use consumable (in inventory)"),
        ("d", "Drop item (in inventory)"),
        ("< / >", "Use stairs (up/down)"),
        (".", "Wait one turn"),
        ("S", "Save game"),
        ("Q", "Quit (saves first)"),
        ("?", "This help screen"),
        ("ESC", "Close menus"),
    ]

    for key, desc in controls:
        _safe_addstr(win, y, 4, f"{key:20s} {desc}"[:max_x - 6])
        y += 1

    y += 1
    _safe_addstr(win, y, 2, "COMBAT", curses.A_BOLD | curses.color_pair(COLOR_TITLE))
    y += 1
    _safe_addstr(win, y, 4, "Move into enemies to attack them.")
    y += 1
    _safe_addstr(win, y, 4, "Damage = weapon dice + STR modifier")
    y += 1
    _safe_addstr(win, y, 4, "Hit chance = d20 + STR mod + weapon bonus >= AC")
    y += 2

    _safe_addstr(win, y, 2, "SYMBOLS", curses.A_BOLD | curses.color_pair(COLOR_TITLE))
    y += 1
    _safe_addstr(win, y, 4, "@ Player  # Wall  . Floor  < > Stairs")
    y += 1
    _safe_addstr(win, y, 4, "Letters = Monsters  ) Weapon  [ Armor  ! Potion  ? Scroll")
    y += 2

    _safe_addstr(win, y, 2, "Press any key to return...", curses.A_DIM)


def render_level_up_screen(win, game: Game, max_x: int, max_y: int) -> None:
    """Render the level up stat selection overlay."""
    if not game.player:
        return

    # Draw overlay box
    box_w = 40
    box_h = 10
    box_x = max(0, (max_x - box_w) // 2)
    box_y = max(0, (max_y - box_h) // 2)

    for y in range(box_h):
        _safe_addstr(win, box_y + y, box_x, " " * box_w, curses.A_REVERSE)

    _safe_addstr(win, box_y + 1, box_x + 2, "LEVEL UP!",
                 curses.A_BOLD | curses.A_REVERSE | curses.color_pair(COLOR_ITEM_WEAPON))
    _safe_addstr(win, box_y + 2, box_x + 2, f"You are now level {game.player.stats.level}!",
                 curses.A_REVERSE)
    _safe_addstr(win, box_y + 4, box_x + 2, "Choose a stat to increase:",
                 curses.A_REVERSE)
    _safe_addstr(win, box_y + 5, box_x + 2,
                 f"[1] STR ({game.player.stats.strength} -> {game.player.stats.strength + 1})",
                 curses.A_REVERSE)
    _safe_addstr(win, box_y + 6, box_x + 2,
                 f"[2] DEX ({game.player.stats.dexterity} -> {game.player.stats.dexterity + 1})",
                 curses.A_REVERSE)
    _safe_addstr(win, box_y + 7, box_x + 2,
                 f"[3] CON ({game.player.stats.constitution} -> {game.player.stats.constitution + 1})",
                 curses.A_REVERSE)


def render_inventory_screen(win, game: Game, max_x: int, max_y: int) -> None:
    """Render the full inventory screen overlay."""
    if not game.player:
        return

    box_w = min(50, max_x - 4)
    box_h = min(25, max_y - 4)
    box_x = max(0, (max_x - box_w) // 2)
    box_y = max(0, (max_y - box_h) // 2)

    # Clear area
    for y in range(box_h):
        _safe_addstr(win, box_y + y, box_x, " " * box_w, curses.A_REVERSE)

    _safe_addstr(win, box_y, box_x + 2, "INVENTORY",
                 curses.A_BOLD | curses.A_REVERSE | curses.color_pair(COLOR_TITLE))
    _safe_addstr(win, box_y + 1, box_x + 2,
                 f"({len(game.player.inventory)}/20 slots)",
                 curses.A_REVERSE)

    y = box_y + 3
    selected = getattr(game, '_inv_selected', None)

    for i, item in enumerate(game.player.inventory):
        if y >= box_y + box_h - 2:
            break
        letter = chr(ord('a') + i)
        desc = item.get_description()
        qty = f" x{item.quantity}" if item.quantity > 1 else ""
        text = f" [{letter}] {desc}{qty}"

        attr = curses.A_REVERSE
        if selected == i:
            attr |= curses.A_BOLD

        _safe_addstr(win, y, box_x + 1, text[:box_w - 2], attr)
        y += 1

    if selected is not None and 0 <= selected < len(game.player.inventory):
        y = box_y + box_h - 3
        _safe_addstr(win, y, box_x + 2, "[e]Equip [u]Use [d]Drop [ESC]Cancel",
                     curses.A_REVERSE | curses.A_DIM)

    y = box_y + box_h - 1
    _safe_addstr(win, y, box_x + 2, "Press letter to select, ESC to close",
                 curses.A_REVERSE | curses.A_DIM)
