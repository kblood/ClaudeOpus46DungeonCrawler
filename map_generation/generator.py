"""Hybrid dungeon generator combining BSP and cellular automata."""
from __future__ import annotations
import random
from typing import List

from map_generation.dungeon_map import DungeonLevel, Room
from map_generation.bsp import build_bsp_tree, create_rooms_from_bsp, get_corridors
from map_generation.cellular import apply_cave_to_room
from map_generation.tile import TileType
from entities.entity import Position
from config import (
    MAP_WIDTH, MAP_HEIGHT, BOSS_LEVELS, CA_CAVE_CHANCE,
    ITEMS_PER_LEVEL_MIN, ITEMS_PER_LEVEL_MAX
)


def generate_level(level_num: int) -> DungeonLevel:
    """Generate a complete dungeon level with hybrid BSP + CA algorithm."""
    dungeon = DungeonLevel(MAP_WIDTH, MAP_HEIGHT, level_num)

    # Build BSP tree and create rooms
    bsp_root = build_bsp_tree(1, 1, MAP_WIDTH - 2, MAP_HEIGHT - 2)
    rooms = create_rooms_from_bsp(bsp_root)

    if len(rooms) < 2:
        # Fallback: create some manual rooms
        rooms = _create_fallback_rooms()

    # Carve rooms
    for room in rooms:
        dungeon.carve_room(room)
    dungeon.rooms = rooms

    # Carve corridors
    corridors = get_corridors(bsp_root)
    for x1, y1, x2, y2 in corridors:
        if random.random() < 0.5:
            dungeon.carve_tunnel_h(x1, x2, y1)
            dungeon.carve_tunnel_v_fixed(y1, y2, x2)
        else:
            dungeon.carve_tunnel_v_fixed(y1, y2, x1)
            dungeon.carve_tunnel_h(x1, x2, y2)

    # Apply cellular automata to some rooms for cave feel
    # Deeper levels have more caves
    cave_chance = min(0.6, CA_CAVE_CHANCE + level_num * 0.015)
    for room in rooms:
        if room.width >= 7 and room.height >= 7 and random.random() < cave_chance:
            if not room.is_boss_room:
                apply_cave_to_room(dungeon.tiles, room)

    # Handle boss rooms
    if level_num in BOSS_LEVELS:
        _create_boss_room(dungeon, rooms)

    # Place stairs
    _place_stairs(dungeon, rooms, level_num)

    # Validate connectivity
    _ensure_connectivity(dungeon)

    # Spawn monsters
    from entities.monster import spawn_monsters_for_level
    spawn_monsters_for_level(dungeon, level_num)

    # Spawn items
    from entities.item import spawn_items_for_level
    spawn_items_for_level(dungeon, level_num)

    return dungeon


def _create_fallback_rooms() -> List[Room]:
    """Create fallback rooms if BSP fails to produce enough."""
    rooms = []
    for i in range(6):
        x = random.randint(2, MAP_WIDTH - 17)
        y = random.randint(2, MAP_HEIGHT - 14)
        w = random.randint(6, 14)
        h = random.randint(6, 10)
        room = Room(x, y, w, h, i)
        overlap = any(room.intersects(r) for r in rooms)
        if not overlap:
            rooms.append(room)
    return rooms


def _create_boss_room(dungeon: DungeonLevel, rooms: List[Room]) -> None:
    """Designate or create a boss room on boss levels."""
    # Find the largest room or create one
    if rooms:
        # Sort by area, pick largest
        boss_room = max(rooms, key=lambda r: r.width * r.height)
        boss_room.is_boss_room = True

        # If room is too small, try to expand it
        if boss_room.width < 12 or boss_room.height < 12:
            # Create a new large room
            for _ in range(20):
                x = random.randint(5, MAP_WIDTH - 18)
                y = random.randint(5, MAP_HEIGHT - 18)
                new_room = Room(x, y, 14, 14, len(rooms))
                new_room.is_boss_room = True
                overlap = any(new_room.intersects(r) for r in rooms)
                if not overlap:
                    dungeon.carve_room(new_room)
                    rooms.append(new_room)
                    # Connect to nearest room
                    nearest = min(rooms[:-1], key=lambda r: abs(r.center.x - new_room.center.x) + abs(r.center.y - new_room.center.y))
                    nc = nearest.center
                    bc = new_room.center
                    dungeon.carve_tunnel_h(nc.x, bc.x, nc.y)
                    dungeon.carve_tunnel_v_fixed(nc.y, bc.y, bc.x)
                    boss_room.is_boss_room = False
                    break


def _place_stairs(dungeon: DungeonLevel, rooms: List[Room], level_num: int) -> None:
    """Place up and down stairs in separate rooms."""
    if len(rooms) < 2:
        # Place in first room if only one
        room = rooms[0]
        dungeon.stairs_up = room.center.copy()
        dungeon.set_tile(dungeon.stairs_up.x, dungeon.stairs_up.y, TileType.STAIRS_UP)
        # Place down stairs offset
        dungeon.stairs_down = Position(room.center.x + 2, room.center.y)
        if dungeon.is_passable(dungeon.stairs_down.x, dungeon.stairs_down.y):
            dungeon.set_tile(dungeon.stairs_down.x, dungeon.stairs_down.y, TileType.STAIRS_DOWN)
        return

    # Place upstairs in first non-boss room
    up_room = next((r for r in rooms if not r.is_boss_room), rooms[0])
    dungeon.stairs_up = up_room.center.copy()
    dungeon.set_tile(dungeon.stairs_up.x, dungeon.stairs_up.y, TileType.STAIRS_UP)

    # Place downstairs in a different, far room
    remaining = [r for r in rooms if r != up_room and not r.is_boss_room]
    if not remaining:
        remaining = [r for r in rooms if r != up_room]

    if remaining:
        # Pick furthest room from upstairs
        down_room = max(remaining, key=lambda r: abs(r.center.x - dungeon.stairs_up.x) + abs(r.center.y - dungeon.stairs_up.y))
        dungeon.stairs_down = down_room.center.copy()
    else:
        dungeon.stairs_down = Position(dungeon.stairs_up.x + 5, dungeon.stairs_up.y)

    if level_num < 20:
        dungeon.set_tile(dungeon.stairs_down.x, dungeon.stairs_down.y, TileType.STAIRS_DOWN)


def _ensure_connectivity(dungeon: DungeonLevel) -> None:
    """Ensure all rooms are connected via flood fill. Connect isolated areas."""
    if not dungeon.rooms:
        return

    # Flood fill from stairs_up position
    start = (dungeon.stairs_up.x, dungeon.stairs_up.y)
    if not dungeon.is_passable(start[0], start[1]):
        # Find first passable tile
        for room in dungeon.rooms:
            c = room.center
            if dungeon.is_passable(c.x, c.y):
                start = (c.x, c.y)
                break

    visited = set()
    stack = [start]
    while stack:
        x, y = stack.pop()
        if (x, y) in visited:
            continue
        if not dungeon.in_bounds(x, y) or not dungeon.is_passable(x, y):
            continue
        visited.add((x, y))
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            stack.append((x + dx, y + dy))

    # Check each room center is reachable
    for room in dungeon.rooms:
        c = room.center
        if (c.x, c.y) not in visited:
            # Connect this room to the nearest visited tile
            nearest = min(visited, key=lambda p: abs(p[0] - c.x) + abs(p[1] - c.y))
            dungeon.carve_tunnel_h(c.x, nearest[0], c.y)
            dungeon.carve_tunnel_v_fixed(c.y, nearest[1], nearest[0])
            # Re-flood from this room
            stack = [(c.x, c.y)]
            while stack:
                x, y = stack.pop()
                if (x, y) in visited:
                    continue
                if not dungeon.in_bounds(x, y) or not dungeon.is_passable(x, y):
                    continue
                visited.add((x, y))
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    stack.append((x + dx, y + dy))
