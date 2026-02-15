"""Entry point for the roguelike dungeon crawler."""
import sys
import curses
from game import Game, GameState
from ui.colors import init_colors
from ui.renderer import Renderer
from systems.input_handler import handle_input


def main(stdscr: curses.window) -> None:
    """Main game function wrapped by curses."""
    # Setup curses
    curses.curs_set(0)  # Hide cursor
    stdscr.nodelay(False)  # Blocking input
    stdscr.keypad(True)  # Enable special keys
    init_colors()

    # Check terminal size
    max_y, max_x = stdscr.getmaxyx()
    if max_x < 80 or max_y < 30:
        stdscr.clear()
        stdscr.addstr(0, 0, f"Terminal too small ({max_x}x{max_y}). Need at least 80x30.")
        stdscr.addstr(1, 0, "Press any key to exit.")
        stdscr.getch()
        return

    game = Game()
    renderer = Renderer(stdscr)

    while game.running:
        renderer.render(game)

        key = stdscr.getch()
        handle_input(key, game, renderer)

        # Check for game over
        if game.player and not game.player.stats.is_alive:
            game.state = GameState.GAME_OVER

        # Check victory
        if game.state == GameState.PLAYING and game.check_victory():
            game.state = GameState.VICTORY


def run() -> None:
    """Entry point with error handling."""
    try:
        curses.wrapper(main)
    except curses.error as e:
        print(f"Terminal error: {e}")
        print("Make sure your terminal supports curses.")
        print("On Windows, install: pip install windows-curses")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nGame interrupted.")
        sys.exit(0)


if __name__ == "__main__":
    run()
