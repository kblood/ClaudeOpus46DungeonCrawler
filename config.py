"""Game configuration constants and settings."""

# Map dimensions
MAP_WIDTH = 80
MAP_HEIGHT = 40
MIN_ROOM_SIZE = 5
MAX_ROOM_WIDTH = 15
MAX_ROOM_HEIGHT = 12
BSP_MIN_LEAF = 8

# UI Layout
SCREEN_WIDTH = 100
SCREEN_HEIGHT = 45
MAP_PANEL_WIDTH = 78
MAP_PANEL_HEIGHT = 30
STATS_PANEL_WIDTH = 20
STATS_PANEL_HEIGHT = 15
MSG_PANEL_HEIGHT = 10
INV_PANEL_WIDTH = 20
INV_PANEL_HEIGHT = 15

# FOV
FOV_RADIUS = 8

# Player defaults
STARTING_HP = 30
STARTING_STR = 12
STARTING_DEX = 14
STARTING_CON = 15
BASE_AC = 10
MAX_INVENTORY = 20

# Dungeon
MAX_DUNGEON_LEVEL = 20
BOSS_LEVELS = [5, 10, 15, 20]
ITEMS_PER_LEVEL_MIN = 2
ITEMS_PER_LEVEL_MAX = 5

# Combat
MIN_DAMAGE = 1

# XP thresholds: level_n = 100 * n * (n + 1) / 2
def xp_for_level(level: int) -> int:
    """Calculate XP required to reach the given level."""
    return int(100 * level * (level + 1) / 2)

# Cellular automata settings
CA_GENERATIONS = 5
CA_BIRTH_THRESHOLD = 6  # B678
CA_SURVIVAL_THRESHOLD = 4  # S345678
CA_CAVE_CHANCE = 0.35  # 30-40% of rooms get cave treatment

# Item rarity weights
RARITY_COMMON = 70
RARITY_UNCOMMON = 20
RARITY_RARE = 8
RARITY_EPIC = 2

# Monster spawn settings
MONSTERS_PER_LEVEL_BASE = 4
MONSTERS_PER_LEVEL_SCALE = 2  # additional per dungeon level

# Pathfinding
PATHFINDING_MAX_STEPS = 200

# Save/load
SAVE_DB_PATH = "savegame.db"
SAVE_VERSION = "1.0"

# Color pair indices (for curses)
COLOR_DEFAULT = 0
COLOR_PLAYER = 1
COLOR_MONSTER = 2
COLOR_BOSS = 3
COLOR_ITEM_WEAPON = 4
COLOR_ITEM_ARMOR = 5
COLOR_ITEM_POTION = 6
COLOR_ITEM_SCROLL = 7
COLOR_WALL = 8
COLOR_FLOOR = 9
COLOR_STAIRS = 10
COLOR_UI_BORDER = 11
COLOR_HP_HIGH = 12
COLOR_HP_MED = 13
COLOR_HP_LOW = 14
COLOR_EXPLORED = 15
COLOR_TITLE = 16
COLOR_XP_BAR = 17


class GameSettings:
    """Runtime game settings."""

    def __init__(self):
        self.difficulty: str = "normal"  # "easy", "normal", "hard"
        self.permadeath: bool = True

    @property
    def damage_multiplier(self) -> float:
        if self.difficulty == "easy":
            return 0.7
        elif self.difficulty == "hard":
            return 1.5
        return 1.0

    @property
    def monster_hp_multiplier(self) -> float:
        if self.difficulty == "easy":
            return 0.8
        elif self.difficulty == "hard":
            return 1.3
        return 1.0
