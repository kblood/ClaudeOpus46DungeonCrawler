"""Combat resolution and damage calculation."""
from __future__ import annotations
import random
from typing import TYPE_CHECKING

from utils.dice import d20, roll_dice_str
from entities.monster import Monster, AIState
from systems.pathfinding import get_next_step
from config import MIN_DAMAGE, FOV_RADIUS

if TYPE_CHECKING:
    from game import Game
    from entities.player import Player


def attack_roll(attacker_str_mod: int, weapon_bonus: int, defender_ac: int) -> bool:
    """Determine if an attack hits."""
    roll = d20()
    total = roll + attacker_str_mod + weapon_bonus
    return total >= defender_ac


def calculate_damage(damage_dice: str, str_modifier: int) -> int:
    """Calculate damage from an attack."""
    base = roll_dice_str(damage_dice)
    total = base + str_modifier
    return max(MIN_DAMAGE, total)


def player_attack_monster(player: Player, monster: Monster, game: Game) -> None:
    """Resolve player attacking a monster."""
    weapon_bonus = player.equipment.get_weapon_bonus()
    damage_dice = player.equipment.get_weapon_damage_dice()
    str_mod = (player.effective_strength - 10) // 2

    if attack_roll(str_mod, weapon_bonus, monster.stats.ac):
        damage = calculate_damage(damage_dice, str_mod)
        monster.stats.hp -= damage

        if game.message_log:
            if monster.stats.is_alive:
                game.message_log.add(
                    f"You hit the {monster.name} for {damage} damage!",
                    "yellow"
                )
            else:
                game.message_log.add(
                    f"You hit the {monster.name} for {damage} damage. The {monster.name} dies!",
                    "green"
                )
                _handle_monster_death(monster, player, game)
    else:
        if game.message_log:
            game.message_log.add(f"You miss the {monster.name}.")


def monster_attack_player(monster: Monster, player: Player, game: Game) -> None:
    """Resolve monster attacking player."""
    str_mod = monster.stats.str_modifier

    if attack_roll(str_mod, 0, player.ac):
        damage = calculate_damage(monster.damage_dice, str_mod)
        player.stats.hp -= damage

        if game.message_log:
            game.message_log.add(
                f"The {monster.name} hits you for {damage} damage!",
                "red"
            )
    else:
        if game.message_log:
            game.message_log.add(f"The {monster.name} misses you.")


def _handle_monster_death(monster: Monster, player: Player, game: Game) -> None:
    """Handle monster death: XP, drops, boss tracking."""
    player.kills += 1
    player.gain_xp(monster.xp_value, game)

    # Boss defeat tracking
    if monster.is_boss:
        game.bosses_defeated.append(monster.name)
        if game.message_log:
            game.message_log.add(
                f"The {monster.name} has been defeated! A great victory!",
                "yellow"
            )

    # Item drops (30% chance)
    if random.random() < 0.3:
        from entities.item import generate_random_item
        from entities.entity import Position
        item = generate_random_item(Position(monster.x, monster.y), game.current_level)
        if game.current_map:
            game.current_map.items.append(item)
            if game.message_log:
                game.message_log.add(f"The {monster.name} drops a {item.name}!")


def process_monster_turn(monster: Monster, game: Game) -> None:
    """Process a single monster's turn using AI behavior."""
    if not game.player or not game.current_map:
        return

    player = game.player
    dx = abs(monster.x - player.x)
    dy = abs(monster.y - player.y)
    distance = max(dx, dy)

    # Check if player is visible to monster
    player_visible = (monster.x, monster.y) in game.visible_tiles and distance <= FOV_RADIUS

    # Update AI state
    if player_visible:
        monster.ai_state = AIState.COMBAT
        monster.last_known_player_pos = player.pos.copy()
        monster.alert_turns = 10
    elif monster.ai_state == AIState.COMBAT:
        monster.alert_turns -= 1
        if monster.alert_turns <= 0:
            monster.ai_state = AIState.IDLE
            monster.last_known_player_pos = None
        else:
            monster.ai_state = AIState.ALERT

    # Act based on state
    if monster.ai_state == AIState.COMBAT:
        # Adjacent? Attack!
        if distance <= 1:
            monster_attack_player(monster, player, game)
        else:
            # Pathfind toward player
            _move_toward(monster, player.pos, game)

    elif monster.ai_state == AIState.ALERT:
        # Move toward last known position
        if monster.last_known_player_pos:
            if monster.x == monster.last_known_player_pos.x and \
               monster.y == monster.last_known_player_pos.y:
                monster.ai_state = AIState.IDLE
                monster.last_known_player_pos = None
            else:
                _move_toward(monster, monster.last_known_player_pos, game)

    elif monster.ai_state == AIState.IDLE:
        # Random wandering
        if random.random() < 0.3:
            _wander(monster, game)


def _move_toward(monster: Monster, target: 'Position', game: Game) -> None:
    """Move monster toward target using A* pathfinding."""
    dungeon = game.current_map
    if not dungeon:
        return

    def is_passable(x: int, y: int) -> bool:
        if not dungeon.is_passable(x, y):
            return False
        # Can't walk through other monsters
        other = dungeon.get_monster_at(x, y)
        if other and other is not monster:
            return False
        return True

    next_pos = get_next_step(monster.pos, target, is_passable)
    if next_pos:
        # Don't walk onto the player
        if next_pos.x == game.player.x and next_pos.y == game.player.y:
            return
        # Don't walk onto other monsters
        if not dungeon.get_monster_at(next_pos.x, next_pos.y):
            monster.pos.x = next_pos.x
            monster.pos.y = next_pos.y


def _wander(monster: Monster, game: Game) -> None:
    """Random movement for idle monsters."""
    dungeon = game.current_map
    if not dungeon:
        return

    dx = random.choice([-1, 0, 1])
    dy = random.choice([-1, 0, 1])
    nx, ny = monster.x + dx, monster.y + dy

    if dungeon.is_passable(nx, ny) and not dungeon.get_monster_at(nx, ny):
        if not (game.player and nx == game.player.x and ny == game.player.y):
            monster.pos.x = nx
            monster.pos.y = ny
