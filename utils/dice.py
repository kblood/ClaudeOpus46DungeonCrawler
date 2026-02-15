"""Dice rolling utilities."""
import random
from typing import Tuple


def roll(num_dice: int, sides: int) -> int:
    """Roll num_dice dice with given sides and return total."""
    return sum(random.randint(1, sides) for _ in range(num_dice))


def d20() -> int:
    """Roll a d20."""
    return random.randint(1, 20)


def parse_dice(dice_str: str) -> Tuple[int, int, int]:
    """Parse dice string like '2d6+3' into (num, sides, bonus)."""
    bonus = 0
    if '+' in dice_str:
        dice_part, bonus_str = dice_str.split('+')
        bonus = int(bonus_str)
    elif '-' in dice_str:
        parts = dice_str.split('-')
        dice_part = parts[0]
        bonus = -int(parts[1])
    else:
        dice_part = dice_str

    if 'd' in dice_part:
        num, sides = dice_part.split('d')
        return int(num), int(sides), bonus
    return 1, int(dice_part), bonus


def roll_dice_str(dice_str: str) -> int:
    """Roll dice from a string like '2d6+3'."""
    num, sides, bonus = parse_dice(dice_str)
    return roll(num, sides) + bonus
