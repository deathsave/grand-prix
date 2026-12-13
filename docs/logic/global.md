Global Config
=============

    Updated 12/12/26.

Everything about the machine is in `config/`, one file for each part: `switches.yaml`,
`coils.yaml`, `lights.yaml`, `playfield.yaml` (ball devices, ball holds and multiballs),
`game.yaml` (balls, player variables and ball saves), `media.yaml` and `sounds.yaml`.
`config/environments/` holds what differs on the machine itself.

The rules are in `modes/`, a folder for each mode. `mode.py` is the mode, with its scores and
times at the top, `scenes.py` is what it puts on the display, and the `.yaml` files are its light
and chime shows.

`is_left_lanes_working` is 0 on the machine: the left lane switches fire without a ball there, so
what depends on them (the left outlane save, Tune Up) is off.
