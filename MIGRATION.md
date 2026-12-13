# Migrating Grand Prix '86 from MPF to vukery

Grand Prix runs on the [Mission Pinball Framework](https://missionpinball.org) 0.57. This branch
moves it to [vukery](https://github.com/vukery/vukery), starting from `vibes` at `8562c0d`, the
version on the machine. Anything not moved yet is listed below, so nothing is lost quietly.

The MPF version is on `vibes`, and in this branch's history before its first commit.

Play what's here with `uv run vuk me`, and run the specs with `uv run vuk you`.

## What's migrated

| MPF | vukery | Notes |
|---|---|---|
| `switches.yaml` | `config/switches.yaml` | all of them, numbers and NC types unchanged. Not `s_activate_playfield`, which was only for tests |
| `coils.yaml`, `flippers.yaml`, `autofire_coils.yaml` | `config/coils.yaml` | all 18 coils, pulse times and hold powers unchanged |
| `lights.yaml`, `rgb_leds.yaml` | `config/lights.yaml` | all 100, numbers unchanged; the light tags are light groups with the same names |
| `ball_devices.yaml`, `playfields.yaml` | `config/playfield.yaml` | as is, but for the Backfire hole's `eject_coil_retry_pulse`: `15ms`, where MPF's said `15s` |
| `sounds.yaml`, `sound_pools.yaml`, `sound_system.yaml` | `config/sounds.yaml`, `config/media.yaml` | 240 sounds and 39 pools; see [Media](#media) for the settings left out |
| `keyboard.yaml` | `config/keyboard.yaml` | as is. The `ctrl` keys that fire coils do nothing: `vuk me` never fires a coil |
| `monitor/` | `config/dashboard.yaml`, `assets/images/playfield.jpg` | 129 positions |
| `images/`, `sounds/`, `videos/`, `fonts/` | `assets/` | one folder each, without `preload/` and what was under it |
| `pit`: scoring, resources, driver names, pit inserts and arrows | mode `pit` | a pit target fills its resource if it's low; all three full posts `green_flag` |
| `timed_switches.yaml` (`shooter_lane_plunged`), `shooter_lane_rolled_back` | mode `pit` | 80 ms open is a plunge; back within 3 s, having hit nothing, is a rollback |
| `diverters.yaml` (`loop_gate`) | mode `loop_gate` | opens for the first plunge, for 5 s. Not yet: opening on a lap under Green Flag, and the 1 s cool down |
| `pit`: the engine sounds | mode `engine_sounds` | starts, idles, laps the pit. It cuts where MPF crossfaded |
| `sound_player.yaml`: names, player up, radio noise, quotes, the ball save callout | mode `race_radio` | and the chimes as a player joins (`chime_default`) |
| `pit_slide` | scene `pit` | coloured words stand in for the gauges |
| `pit`: the ball save as a ball starts | `config/game.yaml` `ball_saves:` | 10 s, 5 s hurry-up, 2 s grace |

## What's left

### To run on the machine

vukery 0.0.70 runs both kinds of board: the four OPP Cypress boards (`opp: true`, legacy) and the
CobraPin satellite. It finds their ports, clears the rules they keep after a restart (what
`code/flippers.py` did), and can fire the slingshots and pop bumpers from the game too.
**It hasn't run on the real boards yet.** The first time, on the machine:

1. Turn the coils' power off.
2. Stop MPF: `sudo systemctl disable --now grand-prix`, and
   `rm ~/.config/autostart/mpf.desktop`: that link starts it again at every login.
3. Put this branch in a folder of its own, so `~/grand-prix` stays as it is for going back:
   `git clone -b feat/vukery-migration git@github.com:deathsave/grand-prix.git ~/grand-prix-vukery`
4. If they're missing: `sudo apt install ffmpeg`, and uv
   (`curl -LsSf https://astral.sh/uv/install.sh | sh`, then open a new terminal). In the new folder:
   `uv sync`, then `DISPLAY=:0 VUK_ENV=production uv run vuk us`. The log lists five boards.
5. Try every switch, then the lamps and the LEDs, in the maintenance mode.
6. Turn the coils' power on, and try each coil there. Then a game: flippers, slingshots, pop
   bumpers. End a ball with a flipper button held: the flipper has to drop.
7. `uv run vuk on` starts it with the machine.

To go back to MPF: `uv run vuk off --remove`, then `sudo systemctl enable --now grand-prix`, and
`ln -s ~/grand-prix/.xubuntu/mpf.desktop ~/.config/autostart/`.

These boards have no watchdog: a coil that's held on stays on if the computer freezes.

Still to do here:

- **The MyPinballs score displays:** a mode here, writing to vukery's `serial_ports:`.
- `.xubuntu/` is MPF's setup. `vuk on` takes its place; the two can't run at once.

### Rules

In the order they build on each other:

1. `green_flag`: laps, wear, the counters that qualify everything else, bad luck, the Racing Gods.
   Out of the pit: Off the Line and the Backfire skill shot.
2. The pit's progress lights, the multiplier, the outlane save, Tune Up, the extra ball.
3. `backfire` and `under_red`.
4. The multiballs: `grooveline`, `luxury`, `grand_prix`; then `red_line`.
5. `pure_evil`.
6. Around the game: `bonus`, `match`, `high_score`, `tilt`, `replay`, `attract`, `tips`.
7. `credits`: vukery has no credits mode yet. With it, start + a flipper for free play.
8. The shaker, start + a flipper to shut down, and the backbox lights (ball, players, player up,
   match, game over).

### Media

Waiting on vukery:

- **Images that follow a value:** the fuel, lube and tires gauges.
- **Loop points** (`loop_start_at`): `the_distance`, `favourite_game`, `groove_thing`.
- **Fades** (`fade_in`, `fade_out`): the engine sounds, `backfire_loop`.
- **`random_force_all` pools** (nine of them): `random` for now, so a sound can repeat before the
  others have played.
- **Events as a sound plays or stops:** `jackpot`, `jackpot_double`.
- **Video:** `dspc-animation`.

Not moved yet: the voice track turns the music down by 16 dB while it plays (MPF: `ducking` on the
track; vukery: on each sound).

### Tools

`bin/cash`, `bin/voice-callout`, `bin/voice-crush` and `bin/attract-lights` still use the MPF
folders (`sounds/preload/`, `shows/`, `config/common/`). The docs site (`docs/`) still describes
the MPF version.
