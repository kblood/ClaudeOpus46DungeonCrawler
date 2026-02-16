#!/usr/bin/env python3
"""Validation script for the roguelike dungeon crawler."""
import os
import subprocess
import sys


def validate():
    checks = []

    # Check git repository
    checks.append(("Git initialized", os.path.exists('.git')))

    # Count commits
    try:
        result = subprocess.run(['git', 'log', '--oneline'],
                                capture_output=True, text=True)
        commit_count = len(result.stdout.strip().split('\n'))
        checks.append((f"Commits ({commit_count}, need 50+)", commit_count >= 50))
    except Exception:
        checks.append(("Commit count", False))

    # Check required files
    required_files = [
        'main.py', 'game.py', 'config.py', 'README.md',
        'entities/entity.py', 'entities/player.py', 'entities/monster.py', 'entities/item.py',
        'map_generation/tile.py', 'map_generation/dungeon_map.py', 'map_generation/bsp.py',
        'map_generation/cellular.py', 'map_generation/generator.py',
        'systems/combat.py', 'systems/fov.py', 'systems/pathfinding.py', 'systems/input_handler.py',
        'persistence/database.py',
        'ui/renderer.py', 'ui/panels.py', 'ui/colors.py',
        'utils/dice.py', 'utils/message_log.py',
    ]
    for file in required_files:
        checks.append((f"File: {file}", os.path.exists(file)))

    # Check JSON code is removed
    checks.append(("JSON save removed", not os.path.exists('persistence/save_json.py')))

    # Verify no JSON save/load references
    try:
        result = subprocess.run(['git', 'grep', 'save_game_json'],
                                capture_output=True, text=True)
        checks.append(("No JSON save references", result.returncode != 0))
    except Exception:
        pass

    # Test imports
    try:
        sys.path.insert(0, '.')
        from game import Game
        checks.append(("Game import", True))
    except Exception as e:
        checks.append(("Game import", False))

    # Test game creation
    try:
        from game import Game
        g = Game()
        g.new_game()
        checks.append(("New game creation", True))
        checks.append(("Player exists", g.player is not None))
        checks.append(("Map exists", g.current_map is not None))
        checks.append(("Rooms generated", len(g.current_map.rooms) >= 2))
        checks.append(("Monsters spawned", len(g.current_map.monsters) >= 1))
        checks.append(("Has weapon", g.player.equipment.weapon is not None))
        checks.append(("Has armor", g.player.equipment.armor is not None))
    except Exception as e:
        checks.append((f"Game creation ({e})", False))

    # Test level generation
    try:
        from map_generation.generator import generate_level
        for lvl in [1, 5, 10, 15, 20]:
            level = generate_level(lvl)
            has_boss = any(m.is_boss for m in level.monsters) if lvl in [5, 10, 15, 20] else True
            checks.append((f"Level {lvl} generation", len(level.rooms) >= 2))
            if lvl in [5, 10, 15, 20]:
                checks.append((f"Level {lvl} boss", has_boss))
    except Exception as e:
        checks.append((f"Level generation ({e})", False))

    # Test FOV
    try:
        from systems.fov import compute_fov
        from game import Game
        g = Game()
        g.new_game()
        visible = compute_fov(g.player.x, g.player.y, 8,
                              lambda x, y: g.current_map.blocks_sight(x, y))
        checks.append(("FOV computation", len(visible) > 0))
    except Exception as e:
        checks.append((f"FOV ({e})", False))

    # Test save/load
    try:
        from persistence.database import save_game_sqlite, load_game_sqlite
        from utils.message_log import MessageLog
        g = Game()
        g.new_game()
        save_game_sqlite(g, 'test_validate.db')
        g2 = Game()
        g2.message_log = MessageLog()
        result = load_game_sqlite(g2, 'test_validate.db')
        checks.append(("SQLite save", True))
        checks.append(("SQLite load", result))
        checks.append(("Save/load HP match", g.player.stats.hp == g2.player.stats.hp))
        checks.append(("Save/load pos match",
                        g.player.x == g2.player.x and g.player.y == g2.player.y))
        os.remove('test_validate.db')
    except Exception as e:
        checks.append((f"Save/load ({e})", False))

    # Test 8+ monster types
    try:
        from entities.monster import MONSTER_TYPES
        checks.append((f"Monster types ({len(MONSTER_TYPES)})", len(MONSTER_TYPES) >= 8))
    except Exception:
        checks.append(("Monster types", False))

    # Print results
    print("\n=== Validation Results ===\n")
    passed = 0
    total = len(checks)

    for check_name, result in checks:
        status = "PASS" if result else "FAIL"
        print(f"  [{status}] {check_name}")
        if result:
            passed += 1

    print(f"\n{passed}/{total} checks passed")

    if passed == total:
        print("\nALL CHECKS PASSED! Challenge complete.")
    else:
        print("\nSome checks failed. Review requirements.")

    return passed == total


if __name__ == '__main__':
    success = validate()
    sys.exit(0 if success else 1)
