"""Field of View using recursive shadowcasting algorithm."""
from __future__ import annotations
from typing import Set, Tuple, Callable

from config import FOV_RADIUS

# Octant multipliers for shadowcasting
# Each octant is defined by (xx, xy, yx, yy) multipliers
OCTANT_MULTIPLIERS = [
    (1, 0, 0, 1),
    (0, 1, 1, 0),
    (0, -1, 1, 0),
    (-1, 0, 0, 1),
    (-1, 0, 0, -1),
    (0, -1, -1, 0),
    (0, 1, -1, 0),
    (1, 0, 0, -1),
]


def compute_fov(origin_x: int, origin_y: int, radius: int,
                blocks_sight: Callable[[int, int], bool]) -> Set[Tuple[int, int]]:
    """Compute field of view from origin using shadowcasting.

    Args:
        origin_x, origin_y: Observer position
        radius: Maximum view distance
        blocks_sight: Function returning True if tile blocks sight

    Returns:
        Set of (x, y) tuples that are visible
    """
    visible: Set[Tuple[int, int]] = set()
    visible.add((origin_x, origin_y))

    for octant in range(8):
        _cast_light(
            origin_x, origin_y, 1, 1.0, 0.0,
            radius, OCTANT_MULTIPLIERS[octant],
            blocks_sight, visible
        )

    return visible


def _cast_light(ox: int, oy: int, row: int,
                start_slope: float, end_slope: float,
                radius: int, mult: Tuple[int, int, int, int],
                blocks_sight: Callable[[int, int], bool],
                visible: Set[Tuple[int, int]]) -> None:
    """Recursive shadowcasting for one octant.

    Args:
        ox, oy: Origin position
        row: Current row being scanned
        start_slope: Starting slope of the scan
        end_slope: Ending slope of the scan
        radius: Max view radius
        mult: Octant multipliers (xx, xy, yx, yy)
        blocks_sight: Blocking function
        visible: Set to add visible tiles to
    """
    if start_slope < end_slope:
        return

    xx, xy, yx, yy = mult

    for j in range(row, radius + 1):
        dx = -j - 1
        dy = -j
        blocked = False
        new_start = start_slope

        while dx <= 0:
            dx += 1

            # Translate dx, dy into map coordinates
            map_x = ox + dx * xx + dy * xy
            map_y = oy + dx * yx + dy * yy

            # Calculate slopes
            l_slope = (dx - 0.5) / (dy + 0.5)
            r_slope = (dx + 0.5) / (dy - 0.5)

            if start_slope < r_slope:
                continue
            elif end_slope > l_slope:
                break

            # Check if within radius
            if dx * dx + dy * dy <= radius * radius:
                visible.add((map_x, map_y))

            if blocked:
                if blocks_sight(map_x, map_y):
                    new_start = r_slope
                    continue
                else:
                    blocked = False
                    start_slope = new_start
            else:
                if blocks_sight(map_x, map_y) and j < radius:
                    blocked = True
                    _cast_light(ox, oy, j + 1, start_slope, l_slope,
                                radius, mult, blocks_sight, visible)
                    new_start = r_slope

        if blocked:
            break
