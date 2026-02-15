"""Map data structure for dungeon levels."""
from __future__ import annotations
from typing import List, Optional, Tuple
from dataclasses import dataclass, field

from entities.entity import Position
from map_generation.tile import Tile, TileType
from config import MAP_WIDTH, MAP_HEIGHT


@dataclass
class Room:
    """A rectangular room in the dungeon."""
    x: int
    y: int
    width: int
    height: int
    room_id: int = 0
    is_boss_room: bool = False

    @property
    def center(self) -> Position:
        return Position(self.x + self.width // 2, self.y + self.height // 2)

    @property
    def x2(self) -> int:
        return self.x + self.width

    @property
    def y2(self) -> int:
        return self.y + self.height

    def intersects(self, other: Room) -> bool:
        """Check if this room overlaps another."""
        return (self.x <= other.x2 and self.x2 >= other.x and
                self.y <= other.y2 and self.y2 >= other.y)

    def contains(self, x: int, y: int) -> bool:
        """Check if a point is inside this room."""
        return self.x < x < self.x2 - 1 and self.y < y < self.y2 - 1


class DungeonLevel:
    """A single dungeon level containing tiles, entities, and items."""

    def __init__(self, width: int = MAP_WIDTH, height: int = MAP_HEIGHT, level_num: int = 1):
        self.width = width
        self.height = height
        self.level_num = level_num
        self.tiles: List[List[Tile]] = [
            [Tile(TileType.WALL) for _ in range(width)]
            for _ in range(height)
        ]
        self.rooms: List[Room] = []
        self.monsters: list = []
        self.items: list = []
        self.stairs_up: Position = Position(0, 0)
        self.stairs_down: Position = Position(0, 0)
        self.explored: List[List[bool]] = [
            [False for _ in range(width)]
            for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        """Check if coordinates are within map bounds."""
        return 0 <= x < self.width and 0 <= y < self.height

    def is_passable(self, x: int, y: int) -> bool:
        """Check if a tile can be walked on."""
        if not self.in_bounds(x, y):
            return False
        return self.tiles[y][x].passable

    def is_blocked(self, x: int, y: int) -> bool:
        """Check if movement to a tile is blocked (by terrain or entity)."""
        if not self.is_passable(x, y):
            return True
        # Check for blocking entities (monsters)
        for monster in self.monsters:
            if monster.x == x and monster.y == y and monster.stats.is_alive:
                return True
        return False

    def blocks_sight(self, x: int, y: int) -> bool:
        """Check if a tile blocks line of sight."""
        if not self.in_bounds(x, y):
            return True
        return self.tiles[y][x].block_sight

    def get_tile(self, x: int, y: int) -> Optional[Tile]:
        """Get tile at position."""
        if self.in_bounds(x, y):
            return self.tiles[y][x]
        return None

    def set_tile(self, x: int, y: int, tile_type: TileType) -> None:
        """Set tile type at position."""
        if self.in_bounds(x, y):
            self.tiles[y][x].set_type(tile_type)

    def carve_room(self, room: Room) -> None:
        """Carve out a room in the map."""
        for y in range(room.y + 1, room.y2 - 1):
            for x in range(room.x + 1, room.x2 - 1):
                if self.in_bounds(x, y):
                    self.tiles[y][x].set_type(TileType.FLOOR)
                    self.tiles[y][x].room_id = room.room_id

    def carve_tunnel_h(self, x1: int, x2: int, y: int) -> None:
        """Carve a horizontal corridor."""
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if self.in_bounds(x, y):
                self.tiles[y][x].set_type(TileType.CORRIDOR)

    def carve_tunnel_v(self, y1: int, y2: int, x: int) -> None:
        """Carve a vertical corridor."""
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if self.in_bounds(x, y):
                self.tiles[x][y].set_type(TileType.CORRIDOR)

    def carve_tunnel_v_fixed(self, y1: int, y2: int, x: int) -> None:
        """Carve a vertical corridor (correct indexing)."""
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if self.in_bounds(x, y):
                self.tiles[y][x].set_type(TileType.CORRIDOR)

    def get_monster_at(self, x: int, y: int):
        """Get monster at position if any."""
        for monster in self.monsters:
            if monster.x == x and monster.y == y and monster.stats.is_alive:
                return monster
        return None

    def get_items_at(self, x: int, y: int) -> list:
        """Get all items at a position."""
        return [item for item in self.items if item.x == x and item.y == y]

    def remove_dead_monsters(self) -> None:
        """Remove dead monsters from the level."""
        self.monsters = [m for m in self.monsters if m.stats.is_alive]
