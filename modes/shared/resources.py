"""What the car needs to race: fuel, lube and tires, each 2 (full), 1 (partial) or 0 (empty)."""

RESOURCES = ("fuel", "lube", "tires")
FULL = 2


def level(player, resource):
    return player.get(f"level_{resource}", 0)


def is_full(player):
    return all(level(player, resource) == FULL for resource in RESOURCES)
