"""A* pathfinding for monster AI."""
from __future__ import annotations
from heapq import heappush, heappop
from typing import List, Optional, Tuple, Callable

from entities.entity import Position
from config import PATHFINDING_MAX_STEPS


def heuristic(a: Tuple[int, int], b: Tuple[int, int]) -> int:
    """Manhattan distance heuristic."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(start: Position, goal: Position,
          is_passable: Callable[[int, int], bool],
          max_steps: int = PATHFINDING_MAX_STEPS) -> Optional[List[Position]]:
    """Find path from start to goal using A* algorithm.

    Args:
        start: Starting position
        goal: Target position
        is_passable: Function(x, y) returning True if tile is walkable
        max_steps: Maximum nodes to explore before giving up

    Returns:
        List of positions from start to goal (including goal), or None if no path found
    """
    start_t = (start.x, start.y)
    goal_t = (goal.x, goal.y)

    frontier: list = []
    heappush(frontier, (0, start_t))
    came_from: dict = {start_t: None}
    cost_so_far: dict = {start_t: 0}
    steps = 0

    while frontier and steps < max_steps:
        _, current = heappop(frontier)
        steps += 1

        if current == goal_t:
            # Reconstruct path
            path = []
            while current is not None:
                path.append(Position(current[0], current[1]))
                current = came_from[current]
            path.reverse()
            return path

        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1),
                       (-1, -1), (-1, 1), (1, -1), (1, 1)]:
            nx, ny = current[0] + dx, current[1] + dy
            next_pos = (nx, ny)

            # Allow walking to the goal even if it's "blocked" (player is there)
            if next_pos != goal_t and not is_passable(nx, ny):
                continue

            # Diagonal movement costs slightly more
            move_cost = 14 if (dx != 0 and dy != 0) else 10
            new_cost = cost_so_far[current] + move_cost

            if next_pos not in cost_so_far or new_cost < cost_so_far[next_pos]:
                cost_so_far[next_pos] = new_cost
                priority = new_cost + heuristic(goal_t, next_pos) * 10
                heappush(frontier, (priority, next_pos))
                came_from[next_pos] = current

    return None  # No path found


def get_next_step(start: Position, goal: Position,
                  is_passable: Callable[[int, int], bool]) -> Optional[Position]:
    """Get the next step along the A* path from start to goal.

    Returns:
        The next position to move to, or None if no path exists
    """
    path = astar(start, goal, is_passable)
    if path and len(path) > 1:
        return path[1]
    return None
