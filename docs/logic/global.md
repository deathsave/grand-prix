Global Config
=============

    Updated 12/12/26.

The machine itself is in `config/`, one file for each part: `switches.yaml`, `coils.yaml`,
`lights.yaml`, `playfield.yaml` (ball devices), `media.yaml` and `sounds.yaml` (only the sounds
that need a setting).
`config/environments/` holds what differs on the machine itself.

The rules are in `modes/`, a folder for each mode. `mode.py` is the mode, with its scores and
times at the top, and its player variables, multiball, ball saves and ball holds. `scenes.py` is
what it puts on the display, and `shows.py` is its light and chime shows.

A sound is a file in `assets/sounds/`, in its track's folder, played by its name. Numbered ones
(`rev1`, `rev2`) are a pool (`rev`): one plays at random.

`is_left_lanes_working` is 0 on the machine: the left lane switches fire without a ball there, so
what depends on them (the left outlane save, Tune Up) is off.
