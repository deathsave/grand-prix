# Migrating Grand Prix '86 from MPF to vukery

Grand Prix ran on the [Mission Pinball Framework](https://missionpinball.org) 0.57. This branch
moves it to [vukery](https://github.com/vukery/vukery), starting from the MPF version at
`8562c0d`, the last one on the machine. Anything not moved yet is listed below, so nothing is lost quietly.

The MPF version is on the `mpf` branch, and in this branch's history before its first commit.

Play what's here with `uv run vuk me`, and run the specs with `uv run vuk you`.

## How it's written

It's a rewrite, not a copy: the MPF version says how the game behaves, and the code is laid out as
vukery's is. YAML is only for what's configured (the hardware, displays, sound settings, keys).
Rules, shows, multiballs, ball saves, ball holds and player variables are Python, in their mode.

## What's migrated

| MPF | vukery | Notes |
|---|---|---|
| `switches.yaml` | `config/switches.yaml` | all of them, numbers and NC types unchanged, but for the flippers: the left button is `0-3-24`, and `0-2-24` the right (MPF's had them the other way around, and its coils). Not `s_activate_playfield`, which was only for tests |
| `coils.yaml`, `flippers.yaml`, `autofire_coils.yaml` | `config/coils.yaml` | all 18 coils, pulse times and hold powers unchanged (the two flippers' numbers swapped, with their switches) |
| `lights.yaml`, `rgb_leds.yaml` | `config/lights.yaml` | all 100, numbers unchanged; the light tags are light groups with the same names |
| `ball_devices.yaml`, `playfields.yaml` | `config/playfield.yaml` | as is, but for the Backfire hole, which kicks less: 8 ms (MPF's said 10), and `10ms` after a few tries (MPF's said `15s`) |
| `sounds.yaml`, `sound_pools.yaml`, `sound_system.yaml` | `config/sounds.yaml`, `config/media.yaml` | 240 sounds, in a folder for each track, and numbered files are the pools. Only the 20 with a setting are listed; see [Media](#media) for the settings left out |
| `keyboard.yaml` | `config/keyboard.yaml` | as is. The `ctrl` keys that fire coils do nothing: `vuk me` never fires a coil |
| `monitor/` | `config/dashboard.yaml`, `assets/images/{playfield,backbox}.jpg` | 129 positions, replotted for a picture each. `s_tilt` and `s_credit` are in the cabinet, so they're only in the list |
| `images/`, `sounds/`, `videos/`, `fonts/` | `assets/` | one folder each, without `preload/` and what was under it. `jersey10` (its license is next to it), a pixel font, has replaced `aldrich` for all but the biggest titles |
| `pit`: scoring, resources, driver names, pit inserts and arrows | mode `pit` | a pit target fills its resource if it's low; all three full posts `green_flag` |
| `timed_switches.yaml` (`shooter_lane_plunged`), `shooter_lane_rolled_back` | vukery's `ball_plunged` and `ball_rolled_back`, from `bd_shooter_lane` | 80 ms open is a plunge (its `exit_count_delay`); back within 4 s (its `eject_timeouts`), having hit nothing, is a rollback |
| `diverters.yaml` (`loop_gate`) | mode `loop_gate` | opens for the first plunge and for each lap under green, for 5 s at most, with the 1 s cool down |
| `pit`: the engine sounds | mode `engine_sounds` | starts, idles, laps the pit |
| `sound_player.yaml`: names, player up, radio noise, quotes, the ball save callout | mode `race_radio` | and the chimes as a player joins (`chime_default`) |
| `pit_slide` | scene `pit` | the gauges' pictures follow their levels |
| `pit`: Tune Up, carrying green over, ball 2's green flag, the evil lap | mode `pit` | |
| `green_flag`: laps, chains, wear and tear, the countdown, sounds | mode `green_flag` | the counters are player variables (`modes/shared/chains.py`), and carry across balls |
| `random_event_player.yaml` | mode `racing_gods` | the same odds |
| the skill shots | mode `skill_shots` | Backfire and Off the Line |
| the multiplier, outlane save, extra ball | modes `multiplier`, `outlane_save`, `awareness` | |
| `light_player.yaml`, `update_progress` | mode `progress_lights` | on as the counts change, not once a second |
| the shaker in each `coil_player.yaml` | mode `shaker` | |
| `backfire`, `under_red`, `pure_evil` | the same, and `backfire_hurry_up` | |
| `grooveline`, `luxury`, `grand_prix`, `red_line` | the same, and `multiballs`, `grand_prix_locks` | the locks are ball holds |
| `attract`, `tips`, `bin/attract-lights` (gone) | modes `tips`, `attract_music`, `attract_lights` | `dspc-animation` is `assets/videos/death_save.mov`, shown in proportion; the light show is worked out as the machine starts, from the dashboard's positions |
| `bonus` | `bonus` (vukery's, its steps overridden) | lines appear without sliding in. The board ends the bonus, once the inserts are out (MPF's `bonus_end` show waited for them) |
| `match` | `match` (vukery's) and `rev_match` | |
| `high_score`, `tilt` | the same (vukery's), with the game's scenes | |
| `code/replay.py` | mode `replay` | vukery's replay, with `adjust = Replay.Growth(...)` |
| `segment_display`, `code/segment_displays.py`, the displays in `attract` and `match` | vukery's `segment_displays:` (`config/media.yaml`); modes `score_displays`, `attract_displays`, and `green_flag`, `pure_evil` and `rev_match` for theirs | `score_displays` tells the board, on `serial_ports:` (`config/hardware.yaml`); `vuk me` draws them, as MPF-MC's emulator did |
| the backbox lights | vukery's `info_lights` (`config/lights.yaml`, `modes/info_lights`) | the player up lights are always white, in attract too (the translite in front of them is cyan); their LEDs are `rgb` (MPF's config: `grb`) |
| `shows/` | `shows.py` in the mode that plays them | Python |
| `pit`: the ball save as a ball starts | mode `pit`: `ball_save` | 10 s, 5 s hurry-up, 2 s grace |

## What's left

### To run on the machine

This was the move from MPF on the machine's old Xubuntu. It runs [vukery-os](https://vukery.com/running/vukery-os/)
now: [Running the machine](docs/running/index.md) says how it's set up.

It runs there: all five boards answer, and the switches, the display and a launched ball work. Not
every coil and lamp has been checked yet. vukery runs both kinds of board, the four OPP Cypress
boards (`opp: true`, legacy) and the CobraPin satellite. It finds their ports, clears the rules they
keep after a restart (what `code/flippers.py` did), and can fire the slingshots and pop bumpers from
the game too.

This branch needs vukery 0.0.82. To set it up:

1. Turn the coils' power off.
2. Stop MPF: `sudo systemctl disable --now grand-prix`, and
   `rm ~/.config/autostart/mpf.desktop`: that link starts it again at every login.
3. Put this branch in a folder of its own, so `~/grand-prix` stays as it is for going back:
   `git clone git@github.com:deathsave/grand-prix.git ~/grand-prix-vukery`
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

- Check the score displays on the machine: that the blank inside `666 666` shows as one, and that the roll-ups (13
  updates a second) keep up. Display 4 needs solder work.
- `.xubuntu/` is MPF's setup, on the `mpf` branch (and in the machine's `~/grand-prix`). `vuk on` takes its
  place; the two can't run at once.

### Rules

1. Start + a flipper to shut down.

Left out on purpose: start + a flipper, held, switched between free play and credits. Anyone could, so
it's in maintenance's adjustments instead.

### Media

Not moved yet:

- **See-through colors** (vukery 0.0.71 has them): a jackpot covers the multiball's picture with its
  color, where MPF's was 60% over it. So do the countdown's numbers.

### Tools

MPF's `bin/` is `scripts/`, run with `uv run` (each script names what it needs). They write to
`assets/sounds/`, with the game's names (`at_the_track1`, where MPF had `at-the-track-1`): the call
outs in `misc/voice-callouts.yaml` and the originals in `misc/voice-originals/` are named that way
too. Sounds no longer go in `sounds.yaml` to be played, so `voice_callout.py add` doesn't add them.
