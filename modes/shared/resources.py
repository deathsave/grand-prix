"""What the car needs to race: fuel, lube and tires, each 2 (full), 1 (partial) or 0 (empty)."""

RESOURCES = ("fuel", "lube", "tires")
FULL = 2
LOW_FLASH = 0.25              # seconds on, and off: a low one's insert and gauge


def level(player, resource):
    return player.get(f"level_{resource}", 0)


def is_full(player):
    return all(level(player, resource) == FULL for resource in RESOURCES)
