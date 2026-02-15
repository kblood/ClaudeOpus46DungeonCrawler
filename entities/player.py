"""Player character class."""
from __future__ import annotations
from typing import List, Optional

from entities.entity import Entity, Position, Stats
from entities.item import Item, Equipment, Consumable, Weapon, Armor, Accessory, ItemType
from config import COLOR_PLAYER, MAX_INVENTORY, BASE_AC, xp_for_level
from utils.dice import roll_dice_str


class Player(Entity):
    """The player character."""

    def __init__(self, pos: Position, stats: Stats):
        super().__init__(pos, "Player", '@', COLOR_PLAYER)
        self.stats = stats
        self.equipment = Equipment()
        self.inventory: List[Item] = []
        self.kills: int = 0
        self.max_level_reached: int = 1

    @property
    def ac(self) -> int:
        """Calculate total Armor Class."""
        base = BASE_AC + self.stats.dex_modifier
        base += self.equipment.get_ac_bonus()
        return base

    @property
    def effective_strength(self) -> int:
        return self.stats.strength + self.equipment.get_stat_bonus("strength")

    @property
    def effective_dexterity(self) -> int:
        return self.stats.dexterity + self.equipment.get_stat_bonus("dexterity")

    @property
    def effective_constitution(self) -> int:
        return self.stats.constitution + self.equipment.get_stat_bonus("constitution")

    def can_pick_up(self) -> bool:
        """Check if inventory has space."""
        return len(self.inventory) < MAX_INVENTORY

    def pick_up(self, item: Item) -> bool:
        """Add item to inventory if space available."""
        if not self.can_pick_up():
            return False

        # Stack consumables
        if item.stackable:
            for inv_item in self.inventory:
                if inv_item.name == item.name and inv_item.stackable:
                    inv_item.quantity += item.quantity
                    return True

        self.inventory.append(item)
        return True

    def drop_item(self, index: int) -> Optional[Item]:
        """Drop item from inventory by index."""
        if 0 <= index < len(self.inventory):
            return self.inventory.pop(index)
        return None

    def use_item(self, index: int, game) -> bool:
        """Use a consumable item."""
        if not (0 <= index < len(self.inventory)):
            return False

        item = self.inventory[index]
        if not isinstance(item, Consumable):
            if game.message_log:
                game.message_log.add(f"You can't use {item.name}.")
            return False

        if item.effect == "heal":
            heal_amount = roll_dice_str(item.value)
            old_hp = self.stats.hp
            self.stats.hp = min(self.stats.max_hp, self.stats.hp + heal_amount)
            healed = self.stats.hp - old_hp
            if game.message_log:
                game.message_log.add(f"You drink the {item.name}. Healed {healed} HP!", "green")

        elif item.effect == "greater_heal":
            heal_amount = roll_dice_str(item.value)
            old_hp = self.stats.hp
            self.stats.hp = min(self.stats.max_hp, self.stats.hp + heal_amount)
            healed = self.stats.hp - old_hp
            if game.message_log:
                game.message_log.add(f"You drink the {item.name}. Healed {healed} HP!", "green")

        elif item.effect == "teleport":
            import random
            level = game.current_map
            if level and level.rooms:
                room = random.choice(level.rooms)
                self.pos = room.center.copy()
                game.fov_recompute = True
                if game.message_log:
                    game.message_log.add("You teleport to a random location!", "cyan")

        elif item.effect == "mapping":
            level = game.current_map
            if level:
                for y in range(level.height):
                    for x in range(level.width):
                        level.explored[y][x] = True
                game.fov_recompute = True
                if game.message_log:
                    game.message_log.add("The scroll reveals the entire map!", "cyan")

        # Reduce quantity or remove
        item.quantity -= 1
        if item.quantity <= 0:
            self.inventory.remove(item)

        return True

    def equip_item(self, index: int, game) -> bool:
        """Equip an item from inventory."""
        if not (0 <= index < len(self.inventory)):
            return False

        item = self.inventory[index]

        if isinstance(item, Weapon):
            # Unequip current weapon
            if self.equipment.weapon:
                self.inventory.append(self.equipment.weapon)
            self.equipment.weapon = item
            self.inventory.pop(index)
            if game.message_log:
                game.message_log.add(f"You equip the {item.name}.", "yellow")
            return True

        elif isinstance(item, Armor):
            if self.equipment.armor:
                self.inventory.append(self.equipment.armor)
            self.equipment.armor = item
            self.inventory.pop(index)
            if game.message_log:
                game.message_log.add(f"You put on the {item.name}.", "cyan")
            return True

        elif isinstance(item, Accessory):
            if self.equipment.accessory:
                self.inventory.append(self.equipment.accessory)
            self.equipment.accessory = item
            self.inventory.pop(index)
            if game.message_log:
                game.message_log.add(f"You wear the {item.name}.", "green")
            return True

        if game.message_log:
            game.message_log.add(f"You can't equip {item.name}.")
        return False

    def gain_xp(self, amount: int, game) -> None:
        """Add XP and check for level up."""
        self.stats.xp += amount
        if game.message_log:
            game.message_log.add(f"You gain {amount} XP!")

        # Check level up
        while self.stats.level < 20:
            needed = xp_for_level(self.stats.level + 1)
            if self.stats.xp >= needed:
                self.level_up(game)
            else:
                break

    def level_up(self, game) -> None:
        """Level up the player."""
        self.stats.level += 1
        # HP increase: 1d8 + CON modifier
        from utils.dice import roll
        hp_gain = roll(1, 8) + self.stats.con_modifier
        hp_gain = max(1, hp_gain)
        self.stats.max_hp += hp_gain
        self.stats.hp = self.stats.max_hp  # Full restore on level up

        if game.message_log:
            game.message_log.add(f"LEVEL UP! You are now level {self.stats.level}!", "yellow")
            game.message_log.add(f"HP increased by {hp_gain}!", "green")

        # Set game state for stat selection
        from game import GameState
        game.state = GameState.LEVEL_UP
