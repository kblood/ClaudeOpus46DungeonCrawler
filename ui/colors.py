"""Color scheme definitions for curses terminal UI."""
import curses
from config import (
    COLOR_PLAYER, COLOR_MONSTER, COLOR_BOSS, COLOR_ITEM_WEAPON,
    COLOR_ITEM_ARMOR, COLOR_ITEM_POTION, COLOR_ITEM_SCROLL,
    COLOR_WALL, COLOR_FLOOR, COLOR_STAIRS, COLOR_UI_BORDER,
    COLOR_HP_HIGH, COLOR_HP_MED, COLOR_HP_LOW, COLOR_EXPLORED,
    COLOR_TITLE, COLOR_XP_BAR
)


def init_colors() -> None:
    """Initialize curses color pairs."""
    if not curses.has_colors():
        return

    curses.start_color()
    curses.use_default_colors()

    # Player: bright white/yellow on black
    curses.init_pair(COLOR_PLAYER, curses.COLOR_YELLOW, -1)
    # Normal monsters: red
    curses.init_pair(COLOR_MONSTER, curses.COLOR_RED, -1)
    # Bosses: magenta
    curses.init_pair(COLOR_BOSS, curses.COLOR_MAGENTA, -1)
    # Weapons: yellow
    curses.init_pair(COLOR_ITEM_WEAPON, curses.COLOR_YELLOW, -1)
    # Armor: cyan
    curses.init_pair(COLOR_ITEM_ARMOR, curses.COLOR_CYAN, -1)
    # Potions: green
    curses.init_pair(COLOR_ITEM_POTION, curses.COLOR_GREEN, -1)
    # Scrolls: blue
    curses.init_pair(COLOR_ITEM_SCROLL, curses.COLOR_BLUE, -1)
    # Walls: white
    curses.init_pair(COLOR_WALL, curses.COLOR_WHITE, -1)
    # Floor: dark (default)
    curses.init_pair(COLOR_FLOOR, curses.COLOR_WHITE, -1)
    # Stairs: white bold
    curses.init_pair(COLOR_STAIRS, curses.COLOR_WHITE, -1)
    # UI borders: cyan
    curses.init_pair(COLOR_UI_BORDER, curses.COLOR_CYAN, -1)
    # HP high: green
    curses.init_pair(COLOR_HP_HIGH, curses.COLOR_GREEN, -1)
    # HP medium: yellow
    curses.init_pair(COLOR_HP_MED, curses.COLOR_YELLOW, -1)
    # HP low: red
    curses.init_pair(COLOR_HP_LOW, curses.COLOR_RED, -1)
    # Explored/dim: dark
    curses.init_pair(COLOR_EXPLORED, curses.COLOR_BLUE, -1)
    # Title: cyan
    curses.init_pair(COLOR_TITLE, curses.COLOR_CYAN, -1)
    # XP bar: magenta
    curses.init_pair(COLOR_XP_BAR, curses.COLOR_MAGENTA, -1)
