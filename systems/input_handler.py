"""Input handling for player actions."""
from __future__ import annotations
import curses
from typing import TYPE_CHECKING

from game import GameState
from map_generation.tile import TileType
from systems.combat import player_attack_monster
from config import FOV_RADIUS

if TYPE_CHECKING:
    from game import Game
    from ui.renderer import Renderer


def handle_input(key: int, game: Game, renderer: Renderer) -> None:
    """Process keyboard input based on current game state."""
    if game.state == GameState.MAIN_MENU:
        _handle_menu_input(key, game)
    elif game.state == GameState.PLAYING:
        _handle_playing_input(key, game)
    elif game.state == GameState.INVENTORY_OPEN:
        _handle_inventory_input(key, game)
    elif game.state == GameState.LEVEL_UP:
        _handle_level_up_input(key, game)
    elif game.state == GameState.GAME_OVER:
        _handle_game_over_input(key, game)
    elif game.state == GameState.VICTORY:
        _handle_victory_input(key, game)
    elif game.state == GameState.HELP_SCREEN:
        _handle_help_input(key, game)


def _handle_menu_input(key: int, game: Game) -> None:
    """Handle main menu input."""
    if key in (ord('n'), ord('N')):
        game.new_game()
    elif key in (ord('l'), ord('L')):
        _load_game(game)
    elif key in (ord('q'), ord('Q')):
        game.running = False


def _handle_playing_input(key: int, game: Game) -> None:
    """Handle input during gameplay."""
    if not game.player or not game.current_map:
        return

    turn_used = False

    # Movement keys
    dx, dy = 0, 0
    if key in (curses.KEY_UP, ord('w'), ord('W'), ord('k')):
        dy = -1
    elif key in (curses.KEY_DOWN, ord('s'), ord('S'), ord('j')):
        dy = 1
    elif key in (curses.KEY_LEFT, ord('a'), ord('A'), ord('h')):
        dx = -1
    elif key in (curses.KEY_RIGHT, ord('d'), ord('D'), ord('l')):
        dx = 1
    elif key in (ord('y'),):  # NW
        dx, dy = -1, -1
    elif key in (ord('u'),):  # NE
        dx, dy = 1, -1
    elif key in (ord('b'),):  # SW
        dx, dy = -1, 1
    elif key in (ord('n'),):  # SE (lowercase n during play is diagonal)
        dx, dy = 1, 1

    if dx != 0 or dy != 0:
        turn_used = _try_move(game, dx, dy)

    # Wait / rest
    elif key in (ord('.'), ord('5')):
        turn_used = True

    # Pick up item
    elif key in (ord('g'), ord('G'), ord(',')):
        turn_used = _try_pickup(game)

    # Inventory
    elif key in (ord('i'), ord('I')):
        game.state = GameState.INVENTORY_OPEN

    # Use stairs
    elif key == ord('<'):
        _try_stairs(game, -1)
        turn_used = True
    elif key == ord('>'):
        _try_stairs(game, 1)
        turn_used = True

    # Save
    elif key in (ord('S'),):
        _save_game(game)

    # Quit
    elif key in (ord('Q'),):
        _save_game(game)
        game.running = False

    # Help
    elif key == ord('?'):
        game.state = GameState.HELP_SCREEN

    # Process monster turns if player used a turn
    if turn_used:
        from systems.fov import compute_fov
        game.visible_tiles = compute_fov(
            game.player.x, game.player.y, FOV_RADIUS,
            lambda x, y: game.current_map.blocks_sight(x, y) if game.current_map else True
        )
        # Update explored
        if game.current_map:
            for tx, ty in game.visible_tiles:
                if game.current_map.in_bounds(tx, ty):
                    game.current_map.explored[ty][tx] = True

        game.process_turn()
        game.fov_recompute = True

        # Check items at feet
        if game.current_map:
            items = game.current_map.get_items_at(game.player.x, game.player.y)
            if items and game.message_log:
                if len(items) == 1:
                    game.message_log.add(f"You see a {items[0].name} here. [g to pick up]")
                else:
                    game.message_log.add(f"You see {len(items)} items here. [g to pick up]")


def _try_move(game: Game, dx: int, dy: int) -> bool:
    """Try to move the player or attack if blocked by monster."""
    player = game.player
    dungeon = game.current_map
    if not player or not dungeon:
        return False

    new_x = player.x + dx
    new_y = player.y + dy

    # Check for monster at target
    monster = dungeon.get_monster_at(new_x, new_y)
    if monster:
        player_attack_monster(player, monster, game)
        if not monster.stats.is_alive:
            dungeon.remove_dead_monsters()
        return True

    # Check passability
    if dungeon.is_passable(new_x, new_y):
        player.move(dx, dy)
        game.fov_recompute = True

        # Track max level reached
        if game.current_level > player.max_level_reached:
            player.max_level_reached = game.current_level

        return True
    else:
        return False


def _try_pickup(game: Game) -> bool:
    """Try to pick up items at player position."""
    player = game.player
    dungeon = game.current_map
    if not player or not dungeon:
        return False

    items = dungeon.get_items_at(player.x, player.y)
    if not items:
        if game.message_log:
            game.message_log.add("Nothing to pick up here.")
        return False

    item = items[0]
    if player.can_pick_up():
        if player.pick_up(item):
            dungeon.items.remove(item)
            if game.message_log:
                game.message_log.add(f"You pick up the {item.name}.", "green")
            return True
    else:
        if game.message_log:
            game.message_log.add("Inventory full!", "red")
    return False


def _try_stairs(game: Game, direction: int) -> None:
    """Try to use stairs."""
    player = game.player
    dungeon = game.current_map
    if not player or not dungeon:
        return

    tile = dungeon.get_tile(player.x, player.y)
    if not tile:
        return

    if direction < 0 and tile.tile_type == TileType.STAIRS_UP:
        if game.current_level == 1:
            if game.message_log:
                game.message_log.add("You are already on the first level.")
        else:
            game.change_level(-1)
    elif direction > 0 and tile.tile_type == TileType.STAIRS_DOWN:
        game.change_level(1)
    else:
        if game.message_log:
            game.message_log.add("No stairs here.")


def _handle_inventory_input(key: int, game: Game) -> None:
    """Handle input in inventory screen."""
    if key == 27 or key == ord('i') or key == ord('I'):  # ESC or i
        game.state = GameState.PLAYING
        return

    if not game.player:
        return

    # Letter selection a-t for inventory slots
    if ord('a') <= key <= ord('t'):
        index = key - ord('a')
        if index < len(game.player.inventory):
            # Sub-menu: use, equip, or drop
            game._inv_selected = index
            return

    # Actions on selected item
    if hasattr(game, '_inv_selected') and game._inv_selected is not None:
        idx = game._inv_selected
        if key in (ord('e'), ord('E')):
            game.player.equip_item(idx, game)
            game._inv_selected = None
        elif key in (ord('u'), ord('U')):
            if game.player.use_item(idx, game):
                game.state = GameState.PLAYING
            game._inv_selected = None
        elif key in (ord('d'), ord('D')):
            item = game.player.drop_item(idx)
            if item and game.current_map:
                item.pos.x = game.player.x
                item.pos.y = game.player.y
                game.current_map.items.append(item)
                if game.message_log:
                    game.message_log.add(f"You drop the {item.name}.")
            game._inv_selected = None
        elif key == 27:  # ESC
            game._inv_selected = None


def _handle_level_up_input(key: int, game: Game) -> None:
    """Handle stat selection on level up."""
    if not game.player:
        return

    if key in (ord('1'), ord('s'), ord('S')):
        game.player.stats.strength += 1
        if game.message_log:
            game.message_log.add(f"Strength increased to {game.player.stats.strength}!", "yellow")
        game.state = GameState.PLAYING
    elif key in (ord('2'), ord('d'), ord('D')):
        game.player.stats.dexterity += 1
        if game.message_log:
            game.message_log.add(f"Dexterity increased to {game.player.stats.dexterity}!", "yellow")
        game.state = GameState.PLAYING
    elif key in (ord('3'), ord('c'), ord('C')):
        game.player.stats.constitution += 1
        # Also increase max HP by 2 for CON increase
        game.player.stats.max_hp += 2
        game.player.stats.hp += 2
        if game.message_log:
            game.message_log.add(f"Constitution increased to {game.player.stats.constitution}!", "yellow")
        game.state = GameState.PLAYING


def _handle_game_over_input(key: int, game: Game) -> None:
    """Handle game over screen input."""
    if key in (ord('n'), ord('N')):
        game.new_game()
    elif key in (ord('q'), ord('Q')):
        game.running = False


def _handle_victory_input(key: int, game: Game) -> None:
    """Handle victory screen input."""
    if key in (ord('n'), ord('N')):
        game.new_game()
    elif key in (ord('q'), ord('Q')):
        game.running = False


def _handle_help_input(key: int, game: Game) -> None:
    """Handle help screen - any key returns to game."""
    game.state = GameState.PLAYING


def _save_game(game: Game) -> None:
    """Save the game."""
    try:
        from persistence.database import save_game_sqlite
        save_game_sqlite(game)
        if game.message_log:
            game.message_log.add("Game saved!", "green")
    except Exception as e:
        if game.message_log:
            game.message_log.add(f"Save failed: {e}", "red")


def _load_game(game: Game) -> None:
    """Load a saved game."""
    try:
        from persistence.database import load_game_sqlite
        if load_game_sqlite(game):
            game.state = GameState.PLAYING
            game.fov_recompute = True
            if game.message_log:
                game.message_log.add("Game loaded!", "green")
        else:
            if game.message_log:
                game.message_log.add("No save file found.", "red")
    except Exception as e:
        if game.message_log:
            game.message_log.add(f"Load failed: {e}", "red")
