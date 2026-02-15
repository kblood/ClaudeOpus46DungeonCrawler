"""Tile class for map representation."""
from __future__ import annotations
from enum import Enum, auto


class TileType(Enum):
    """Types of tiles in the dungeon."""
    WALL = auto()
    FLOOR = auto()
    CORRIDOR = auto()
    DOOR = auto()
    STAIRS_UP = auto()
    STAIRS_DOWN = auto()


class Tile:
    """A single map tile."""

    __slots__ = ('tile_type', 'blocked', 'block_sight', 'explored', 'char', 'room_id')

    def __init__(self, tile_type: TileType = TileType.WALL):
        self.tile_type = tile_type
        self.blocked = tile_type == TileType.WALL
        self.block_sight = tile_type == TileType.WALL
        self.explored = False
        self.room_id = -1

        if tile_type == TileType.WALL:
            self.char = '#'
        elif tile_type == TileType.FLOOR:
            self.char = '.'
        elif tile_type == TileType.CORRIDOR:
            self.char = '.'
        elif tile_type == TileType.DOOR:
            self.char = '+'
        elif tile_type == TileType.STAIRS_UP:
            self.char = '<'
        elif tile_type == TileType.STAIRS_DOWN:
            self.char = '>'
        else:
            self.char = ' '

    def set_type(self, tile_type: TileType) -> None:
        """Change tile type and update properties."""
        self.tile_type = tile_type
        self.blocked = tile_type == TileType.WALL
        self.block_sight = tile_type == TileType.WALL

        chars = {
            TileType.WALL: '#', TileType.FLOOR: '.', TileType.CORRIDOR: '.',
            TileType.DOOR: '+', TileType.STAIRS_UP: '<', TileType.STAIRS_DOWN: '>'
        }
        self.char = chars.get(tile_type, ' ')

    @property
    def passable(self) -> bool:
        """Whether an entity can walk on this tile."""
        return not self.blocked
