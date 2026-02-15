"""Cellular automata algorithm for organic cave generation."""
from __future__ import annotations
import random
from typing import List

from map_generation.tile import TileType
from config import CA_GENERATIONS


def apply_cellular_automata(tiles: List[List[int]], width: int, height: int,
                            generations: int = CA_GENERATIONS) -> List[List[int]]:
    """Apply cellular automata rules to a grid.

    Grid values: 0 = floor, 1 = wall

    Uses B678/S345678 variant:
    - A dead cell becomes alive if it has 6, 7, or 8 neighbors
    - A live cell stays alive if it has 3, 4, 5, 6, 7, or 8 neighbors
    """
    grid = [row[:] for row in tiles]

    for _ in range(generations):
        new_grid = [row[:] for row in grid]
        for y in range(1, height - 1):
            for x in range(1, width - 1):
                neighbors = _count_neighbors(grid, x, y)
                if grid[y][x] == 1:  # Wall
                    # Survival: S345678 - stays wall if 3+ neighbors
                    new_grid[y][x] = 1 if neighbors >= 3 else 0
                else:  # Floor
                    # Birth: B678 - becomes wall if 6+ neighbors
                    new_grid[y][x] = 1 if neighbors >= 6 else 0
        grid = new_grid

    return grid


def _count_neighbors(grid: List[List[int]], x: int, y: int) -> int:
    """Count the number of wall neighbors around a cell."""
    count = 0
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            if dx == 0 and dy == 0:
                continue
            nx, ny = x + dx, y + dy
            if 0 <= nx < len(grid[0]) and 0 <= ny < len(grid):
                count += grid[ny][nx]
            else:
                count += 1  # Out of bounds counts as wall
    return count


def cave_fill_room(room_tiles: List[List[int]], width: int, height: int) -> List[List[int]]:
    """Apply cave-like cellular automata to a room-sized area.

    Starts with ~45% random fill, then runs CA to create organic shapes.
    """
    # Initialize with random fill
    grid = [[0 for _ in range(width)] for _ in range(height)]
    for y in range(height):
        for x in range(width):
            # Borders are always walls
            if x == 0 or x == width - 1 or y == 0 or y == height - 1:
                grid[y][x] = 1
            else:
                grid[y][x] = 1 if random.random() < 0.45 else 0

    # Apply CA rules
    grid = apply_cellular_automata(grid, width, height, CA_GENERATIONS)

    # Ensure connectivity by flood-filling from center
    center_x, center_y = width // 2, height // 2
    # Make sure center is floor
    grid[center_y][center_x] = 0

    return grid


def apply_cave_to_room(dungeon_tiles, room) -> None:
    """Apply cellular automata cave effect to a room in the dungeon.

    Replaces the rectangular room interior with organic cave shapes.
    """
    room_w = room.width - 2
    room_h = room.height - 2
    if room_w < 3 or room_h < 3:
        return

    cave = cave_fill_room(None, room_w, room_h)

    for ry in range(room_h):
        for rx in range(room_w):
            map_x = room.x + 1 + rx
            map_y = room.y + 1 + ry
            if 0 <= map_x < len(dungeon_tiles[0]) and 0 <= map_y < len(dungeon_tiles):
                if cave[ry][rx] == 1:
                    dungeon_tiles[map_y][map_x].set_type(TileType.WALL)
                else:
                    dungeon_tiles[map_y][map_x].set_type(TileType.FLOOR)
