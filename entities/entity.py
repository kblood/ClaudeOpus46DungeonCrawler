"""Base Entity class for all game objects."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Position:
    """2D position on the map."""
    x: int = 0
    y: int = 0

    def distance_to(self, other: Position) -> float:
        """Calculate Chebyshev distance to another position."""
        return max(abs(self.x - other.x), abs(self.y - other.y))

    def manhattan_distance(self, other: Position) -> float:
        """Calculate Manhattan distance to another position."""
        return abs(self.x - other.x) + abs(self.y - other.y)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Position):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def copy(self) -> Position:
        return Position(self.x, self.y)


@dataclass
class Stats:
    """Combat statistics for entities."""
    hp: int = 20
    max_hp: int = 20
    strength: int = 10
    dexterity: int = 10
    constitution: int = 10
    ac: int = 10
    level: int = 1
    xp: int = 0

    @property
    def str_modifier(self) -> int:
        """Strength modifier: +1 per 2 STR above 10."""
        return (self.strength - 10) // 2

    @property
    def dex_modifier(self) -> int:
        """Dexterity modifier: +1 per 2 DEX above 10."""
        return (self.dexterity - 10) // 2

    @property
    def con_modifier(self) -> int:
        """Constitution modifier."""
        return (self.constitution - 10) // 2

    @property
    def is_alive(self) -> bool:
        return self.hp > 0


class Entity:
    """Base class for all game entities (player, monsters, items)."""

    def __init__(self, pos: Position, name: str, char: str, color: int = 0):
        self.pos = pos
        self.name = name
        self.char = char
        self.color = color
        self.blocks_movement = True

    @property
    def x(self) -> int:
        return self.pos.x

    @x.setter
    def x(self, value: int) -> None:
        self.pos.x = value

    @property
    def y(self) -> int:
        return self.pos.y

    @y.setter
    def y(self, value: int) -> None:
        self.pos.y = value

    def move(self, dx: int, dy: int) -> None:
        """Move entity by delta."""
        self.pos.x += dx
        self.pos.y += dy
