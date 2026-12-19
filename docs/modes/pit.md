Pit Mode
========

The base mode, `modes/pit/mode.py`. It runs under everything else for as long as a ball is in play.

![Pit Mode](../images/screens/pit.jpg)

What it does
------------

- Names the driver (Juan, Deuce, Trey or Ford) by player number.
- Picks the ball's evil lap (see [Pure Evil](pure-evil.md)).
- Scores 10 for nearly every switch, and 100 for the pit targets.
- Fills fuel, lube and tires: a pit target fills its resource if it's low. All three full starts
  Green Flag, except under a red flag.
- Offers a tire change with every hit of the tires target (see [Hards or softs](#hards-or-softs)).
- **Tune Up:** the left inlane fills a low one, picked at random. It's off on the machine for now: see
  [Switches](../machine/switches.md#the-left-lanes).
- Saves the ball: 10 seconds from the first thing it hits, and 2 more of grace.
- Starts Green Flag with the ball if the last one ended under green, or on ball 2 if the player
  hasn't raced yet.
- Keeps track of whether the ball has hit anything yet, for the loop gate. What a plunge is
  comes from vukery's shooter lane: `ball_plunged` once its switch has been open for 80 ms (it
  bounces as a ball rolls in), and `ball_rolled_back` for the ball back within 3 seconds, having
  hit nothing.

The display is the view from the driver's seat. The gauges' pictures follow the levels: 2 is full,
1 is partial and 0 is empty.

Hards or softs
--------------

`modes/tire_change/mode.py`. A hit of the tires target in the pit (not under green) posts
`tire_change_offered`, which starts it for 5 seconds: the `tire_question` scene and the
`switch_to_softs` (or `switch_to_hards`) callout ask the driver to hold both flippers for the other
tires. Holding both (`flipper_cancel`) for a second changes the player's `tires` (`Hards` or
`Softs`), cuts the question short, plays `pit_tires`, then `softs_installed` (or
`hards_installed`) once its 1.6 seconds of air guns are done, shows `tires_on` and posts
`tires_changed`. While it asks, the hold doesn't bring up the Pit Crew's tip.

| | Hards (every player starts on them) | Softs |
|---|---|---|
| A lap | 25,000 | 50,000 |
| The Racing Gods | every 3rd time around | every 2nd |

They stay from ball to ball. The driver's seat shows them on the tires gauge,
hards in green and softs in purple (`HARDS` and `SOFTS` in `modes/shared/theme.py`).

The modes that start with the pit and run alongside it are in [the list of modes](index.md#every-mode).

![Fuel](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/fuel.jpeg)
![Lube](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/lube.jpeg)
![Tires](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/tires.jpeg)
