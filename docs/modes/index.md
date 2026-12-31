Modes
=====

How the game's rules fit together. To learn to play, start with [How to play](../how-to-play.md); these
pages are for working on it.

Every rule is a mode: a folder in `modes/`, with the mode in `mode.py`. Its scores and times are at the
top, with its player variables, ball saves and ball holds. `scenes.py` is what it puts on the display,
and `shows.py` its light and chime shows. What several modes use (the colors, the chains, what the
multiballs are built on) is in `modes/shared/`. vukery's docs explain
[how a mode works](https://vukery.com/modes/) and
[how games are written](https://vukery.com/getting-started/conventions/).

To try a mode, click it in `vuk me`'s mode list: its
[cue](https://vukery.com/modes/#cues) plays the way there. Green Flag fuels up from the pit; each
multiball fills its chain and takes its shot; Backfire Pops, Red Flag and Pure Evil start from the
race. Specs start the same way, with `game.cue("grooveline")`.

The race
--------

```mermaid
graph TD
  START[/"A ball starts"/] --> PIT["Pit"]
  PIT -- "fuel, lube and tires full" --> GREEN["Green Flag"]
  PIT -- "Backfire skill shot" --> GREEN
  GREEN -- "3rd time around" --> GODS{"Racing Gods"}
  GODS -- "kindness, or wear" --> GREEN
  GODS -- "a wreck" --> RED["Red Flag"]
  GODS -- "bad luck" --> DRAIN(("The flippers die"))
  RED -- "Pot Hole" --> GREEN
  GREEN -- "something ran out" --> HURRY["15 seconds to backfire"]
  HURRY -- "spinner, Backfire Hole" --> POPS["Backfire Pops"]
  HURRY -- "too late" --> PIT
  POPS -- "10 pops" --> GREEN
  POPS -- "30 seconds" --> PIT
  GREEN -- "the evil lap" --> EVIL["Pure Evil"]
  EVIL -- "drop target, or 40 seconds" --> GREEN
```

Pure Evil and the multiballs run over Green Flag; the race goes on underneath.

The multiballs
--------------

```mermaid
graph LR
  LAPS["10 laps"] --> GROOVE["Grooveline"]
  STEPS["10 Luxury steps"] --> LUX["Lap of Luxury"]
  LOCKS["GRAND and PRIX, locked"] --> GP["Grand Prix"]
  GROOVE --> REDLINE["Red Line"]
  LUX --> REDLINE
  GP --> REDLINE
```

Every mode
----------

**The race**

| Mode | What it does |
|---|---|
| `pit` | [The pit](pit.md), under everything else while a ball is in play |
| `pit_gauges`, `tune_up`, `evil_lap`, `first_plunge` | [The pit's](pit.md): its inserts, Tune Up, the ball's evil lap, and the first plunge's hurry-up |
| `green_flag` | [Green Flag](green-flag.md), the main mode |
| `countdown`, `wear_and_tear`, `chain_targets`, `race_sounds` | [Green Flag's](green-flag.md): the start, what sends the car back to the pit, the GRAND and PRIX targets, and the track's sounds |
| `racing_gods` | [Every third time around](green-flag.md#the-racing-gods) |
| `pit_stop` | [The first ball's hurry-up](pit.md#pit-stop), from the plunge to getting under green |
| `tire_change` | [Hards or softs](pit.md#hards-or-softs), asked in the pit |
| `skill_shots` | [Backfire and Off the Line](green-flag.md#skill-shots) |
| `backfire_hurry_up`, `backfire` | [Backfire Pops](backfire-pops.md), and the 15 seconds to get in |
| `under_red` | [The red flag](under-red.md) |
| `pure_evil` | [Pure Evil](pure-evil.md) |
| `multiplier` | [1X, 2X and 5X](multiplier.md) |
| `awareness`, `outlane_save` | [The extra ball and the outlane save](extra-ball.md) |

**Multiballs**

| Mode | What it does |
|---|---|
| `multiballs` | [Which one is ready](multiballs/index.md), and what starts it |
| `grooveline`, `luxury`, `grand_prix`, `red_line` | [Grooveline](multiballs/grooveline.md), [Lap of Luxury](multiballs/lap-of-luxury.md), [Grand Prix](multiballs/grand-prix.md) and [Red Line](multiballs/red-line.md) |
| `red_line_heart` | [Red Line's breathing and heartbeat](multiballs/red-line.md) |
| `grand_prix_locks` | [The balls locked for Grand Prix](multiballs/grand-prix.md#activation) |

**Between balls and games**

| Mode | What it does |
|---|---|
| `bonus` | [The end of ball bonus](end-of-ball.md#bonus) |
| `high_score` | [The champions](end-of-ball.md#high-scores) |
| `lap_record` | [Each player's fastest lap, and beating the record](end-of-ball.md#high-scores) |
| `match`, `rev_match` | [Rev Match](end-of-ball.md#rev-match) |
| `tilt` | [Danger, danger](end-of-ball.md#tilt) |
| `replay` | [The replay score](replay.md) |
| `credits` | [Quarters](credits.md) |
| `tips`, `attract_music`, `attract_lights`, `attract_displays` | [Between games](between-games.md) |
| `hold_for_tip` | [A tip while you play](between-games.md#tips) |

**The machine**

| Mode | What it does |
|---|---|
| `loop_gate` | Opens the gate for the first plunge, and for each lap under green |
| `engine_sounds`, `race_radio` | [The engine and the radio](../media/sound.md) |
| `score_displays` | [The four score displays](../media/displays.md#the-score-displays) |
| `arrivals` | [How a mode's scene arrives on the apron](../media/displays.md#the-apron), in blocks |
| `progress_lights`, `info_lights` | [The inserts and the backbox](../machine/lights.md) |
| `shaker` | The shaker motor |
| `spins` | The spinner and the swerves [light Luxury](multiballs/lap-of-luxury.md), in the pit too |
