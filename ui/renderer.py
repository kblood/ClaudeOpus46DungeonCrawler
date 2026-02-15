"""Main UI rendering orchestration."""
from __future__ import annotations
import curses
from typing import TYPE_CHECKING

from game import GameState
from ui.panels import (
    render_map_panel, render_stats_panel, render_inventory_panel,
    render_message_panel, render_title_screen, render_game_over_screen,
    render_victory_screen, render_help_screen, render_level_up_screen,
    render_inventory_screen
)
from systems.fov import compute_fov
from config import FOV_RADIUS

if TYPE_CHECKING:
    from game import Game


class Renderer:
    """Main rendering orchestrator for the game UI."""

    def __init__(self, stdscr: curses.window):
        self.stdscr = stdscr
        self.max_y, self.max_x = stdscr.getmaxyx()

    def render(self, game: Game) -> None:
        """Render the current game state."""
        self.stdscr.erase()
        self.max_y, self.max_x = self.stdscr.getmaxyx()

        try:
            if game.state == GameState.MAIN_MENU:
                render_title_screen(self.stdscr, self.max_x, self.max_y)
            elif game.state == GameState.PLAYING:
                self._render_game(game)
            elif game.state == GameState.INVENTORY_OPEN:
                self._render_game(game)
                render_inventory_screen(self.stdscr, game, self.max_x, self.max_y)
            elif game.state == GameState.LEVEL_UP:
                self._render_game(game)
                render_level_up_screen(self.stdscr, game, self.max_x, self.max_y)
            elif game.state == GameState.GAME_OVER:
                render_game_over_screen(self.stdscr, game, self.max_x, self.max_y)
            elif game.state == GameState.VICTORY:
                render_victory_screen(self.stdscr, game, self.max_x, self.max_y)
            elif game.state == GameState.HELP_SCREEN:
                render_help_screen(self.stdscr, self.max_x, self.max_y)
        except curses.error:
            pass

        self.stdscr.noutrefresh()
        curses.doupdate()

    def _render_game(self, game: Game) -> None:
        """Render the main game view with all panels."""
        if not game.player or not game.current_map:
            return

        # Recompute FOV if needed
        if game.fov_recompute:
            game.visible_tiles = compute_fov(
                game.player.x, game.player.y, FOV_RADIUS,
                lambda x, y: game.current_map.blocks_sight(x, y) if game.current_map else True
            )
            # Update explored tiles
            for tx, ty in game.visible_tiles:
                if game.current_map.in_bounds(tx, ty):
                    game.current_map.explored[ty][tx] = True
            game.fov_recompute = False

        # Calculate panel dimensions
        map_w = min(self.max_x - 22, 78)
        map_h = min(self.max_y - 12, 30)
        stats_x = map_w + 1
        stats_w = min(self.max_x - map_w - 1, 21)
        msg_h = min(self.max_y - map_h - 1, 10)

        # Render panels
        render_map_panel(self.stdscr, game, 0, 0, map_w, map_h)
        render_stats_panel(self.stdscr, game, stats_x, 0, stats_w, map_h)
        render_message_panel(self.stdscr, game, 0, map_h, map_w, msg_h)
        render_inventory_panel(self.stdscr, game, stats_x, map_h, stats_w, msg_h)

        # Bottom status bar
        bar_y = min(self.max_y - 1, map_h + msg_h)
        status = "[?]Help [S]Save [Q]Quit | Arrows:Move [g]Get [i]Inv [e]Equip [<>]Stairs"
        try:
            self.stdscr.addnstr(bar_y, 0, status, self.max_x - 1)
        except curses.error:
            pass
