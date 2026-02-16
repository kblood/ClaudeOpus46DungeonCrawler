"""Core game state management and main loop."""
from __future__ import annotations
from enum import Enum, auto
from typing import Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from entities.player import Player
    from map_generation.dungeon_map import DungeonLevel
    from utils.message_log import MessageLog


class GameState(Enum):
    """Game state machine states."""
    MAIN_MENU = auto()
    PLAYING = auto()
    INVENTORY_OPEN = auto()
    LEVEL_UP = auto()
    GAME_OVER = auto()
    VICTORY = auto()
    HELP_SCREEN = auto()
    TARGETING = auto()


class Game:
    """Main game class managing all state."""

    def __init__(self):
        self.state: GameState = GameState.MAIN_MENU
        self.player: Optional[Player] = None
        self.dungeon_levels: dict[int, DungeonLevel] = {}
        self.current_level: int = 1
        self.turn_count: int = 0
        self.player_turn: bool = True
        self.running: bool = True
        self.message_log: Optional[MessageLog] = None
        from config import GameSettings
        self.settings: GameSettings = GameSettings()
        self._inv_selected: int | None = None
        self.bosses_defeated: List[str] = []
        self.fov_recompute: bool = True
        self.visible_tiles: set = set()

    @property
    def current_map(self) -> Optional[DungeonLevel]:
        """Get the current dungeon level map."""
        return self.dungeon_levels.get(self.current_level)

    def new_game(self) -> None:
        """Initialize a new game."""
        from entities.player import Player
        from entities.entity import Position, Stats
        from utils.message_log import MessageLog
        from map_generation.generator import generate_level

        self.message_log = MessageLog()
        self.turn_count = 0
        self.current_level = 1
        self.bosses_defeated = []
        self.dungeon_levels = {}
        self.player_turn = True

        # Create player with starting stats
        self.player = Player(
            pos=Position(0, 0),
            stats=Stats(
                hp=30, max_hp=30,
                strength=12, dexterity=14, constitution=15,
                ac=12, level=1, xp=0
            )
        )

        # Generate first level
        level = generate_level(1)
        self.dungeon_levels[1] = level

        # Place player at upstairs position
        self.player.pos = level.stairs_up.copy()

        # Give starting equipment
        from entities.item import create_starting_equipment
        create_starting_equipment(self.player)

        self.state = GameState.PLAYING
        self.fov_recompute = True
        self.message_log.add("Welcome to the dungeon! Press ? for help.", "yellow")

    def process_turn(self) -> None:
        """Process a single game turn (all monsters act)."""
        if self.current_map is None:
            return

        from systems.combat import process_monster_turn

        for monster in self.current_map.monsters[:]:
            if monster.stats.is_alive:
                process_monster_turn(monster, self)

        self.turn_count += 1

    def change_level(self, direction: int) -> None:
        """Change dungeon level. direction: +1 for down, -1 for up."""
        new_level = self.current_level + direction
        if new_level < 1 or new_level > 20:
            if self.message_log:
                self.message_log.add("You can't go that way.")
            return

        if new_level not in self.dungeon_levels:
            from map_generation.generator import generate_level
            level = generate_level(new_level)
            self.dungeon_levels[new_level] = level

        self.current_level = new_level
        level = self.dungeon_levels[new_level]

        # Place player at appropriate stairs
        if direction > 0:
            self.player.pos = level.stairs_up.copy()
        else:
            self.player.pos = level.stairs_down.copy()

        self.fov_recompute = True
        if self.message_log:
            self.message_log.add(f"You enter dungeon level {new_level}.")
            if new_level in (5, 10, 15, 20):
                self.message_log.add("You sense a powerful presence on this level!", "red")

    def check_victory(self) -> bool:
        """Check if all bosses are defeated."""
        required_bosses = 4  # Levels 5, 10, 15, 20
        return len(self.bosses_defeated) >= required_bosses
