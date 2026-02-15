"""BSP (Binary Space Partitioning) tree algorithm for room generation."""
from __future__ import annotations
import random
from typing import List, Optional, Tuple

from map_generation.dungeon_map import Room
from config import BSP_MIN_LEAF, MIN_ROOM_SIZE, MAX_ROOM_WIDTH, MAX_ROOM_HEIGHT


class BSPNode:
    """A node in the BSP tree representing a rectangular area."""

    def __init__(self, x: int, y: int, width: int, height: int):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.left: Optional[BSPNode] = None
        self.right: Optional[BSPNode] = None
        self.room: Optional[Room] = None

    def split(self, min_size: int = BSP_MIN_LEAF) -> bool:
        """Split this node into two children."""
        if self.left is not None or self.right is not None:
            return False

        # Decide split direction
        split_h = random.choice([True, False])
        if self.width > self.height * 1.25:
            split_h = False
        elif self.height > self.width * 1.25:
            split_h = True

        max_size = (self.height if split_h else self.width) - min_size
        if max_size <= min_size:
            return False

        split_pos = random.randint(min_size, max_size)

        if split_h:
            self.left = BSPNode(self.x, self.y, self.width, split_pos)
            self.right = BSPNode(self.x, self.y + split_pos, self.width, self.height - split_pos)
        else:
            self.left = BSPNode(self.x, self.y, split_pos, self.height)
            self.right = BSPNode(self.x + split_pos, self.y, self.width - split_pos, self.height)

        return True

    def get_room(self) -> Optional[Room]:
        """Get the room from this node or a child's room."""
        if self.room is not None:
            return self.room
        left_room = self.left.get_room() if self.left else None
        right_room = self.right.get_room() if self.right else None
        if left_room and right_room:
            return random.choice([left_room, right_room])
        return left_room or right_room

    def is_leaf(self) -> bool:
        """Check if this is a leaf node."""
        return self.left is None and self.right is None


def build_bsp_tree(x: int, y: int, width: int, height: int,
                   max_depth: int = 5) -> BSPNode:
    """Build a BSP tree by recursively splitting the space."""
    root = BSPNode(x, y, width, height)
    nodes = [root]

    for _ in range(max_depth):
        new_nodes = []
        for node in nodes:
            if node.is_leaf():
                if node.width > BSP_MIN_LEAF * 2 or node.height > BSP_MIN_LEAF * 2:
                    if node.split():
                        new_nodes.append(node.left)
                        new_nodes.append(node.right)
        if not new_nodes:
            break
        nodes = new_nodes

    return root


def create_rooms_from_bsp(root: BSPNode, room_id_start: int = 0) -> List[Room]:
    """Create rooms in BSP leaf nodes."""
    rooms: List[Room] = []
    room_id = room_id_start
    leaves = _get_leaves(root)

    for leaf in leaves:
        # Create a room smaller than the leaf
        room_width = random.randint(
            max(MIN_ROOM_SIZE, leaf.width // 3),
            min(MAX_ROOM_WIDTH, leaf.width - 2)
        )
        room_height = random.randint(
            max(MIN_ROOM_SIZE, leaf.height // 3),
            min(MAX_ROOM_HEIGHT, leaf.height - 2)
        )

        # Position room randomly within leaf
        room_x = leaf.x + random.randint(1, max(1, leaf.width - room_width - 1))
        room_y = leaf.y + random.randint(1, max(1, leaf.height - room_height - 1))

        room = Room(room_x, room_y, room_width, room_height, room_id)
        leaf.room = room
        rooms.append(room)
        room_id += 1

    return rooms


def get_corridors(root: BSPNode) -> List[Tuple[int, int, int, int]]:
    """Get corridor connection points between BSP siblings."""
    corridors: List[Tuple[int, int, int, int]] = []
    _connect_rooms(root, corridors)
    return corridors


def _connect_rooms(node: BSPNode, corridors: List[Tuple[int, int, int, int]]) -> None:
    """Recursively connect rooms in BSP tree via their centers."""
    if node.left is None or node.right is None:
        return

    _connect_rooms(node.left, corridors)
    _connect_rooms(node.right, corridors)

    left_room = node.left.get_room()
    right_room = node.right.get_room()

    if left_room and right_room:
        lc = left_room.center
        rc = right_room.center
        corridors.append((lc.x, lc.y, rc.x, rc.y))


def _get_leaves(node: BSPNode) -> List[BSPNode]:
    """Get all leaf nodes from BSP tree."""
    if node.is_leaf():
        return [node]
    leaves = []
    if node.left:
        leaves.extend(_get_leaves(node.left))
    if node.right:
        leaves.extend(_get_leaves(node.right))
    return leaves
