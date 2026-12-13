Pit Mode
========

    Updated 12/12/26.

The base mode, `modes/pit/mode.py`. It runs under everything else for as long as a ball is in play.

![Pit Mode](https://github.com/deathsave/grand-prix/raw/main/misc/images/screens/pit.png)

What it does
------------

- Names the driver (Juan, Deuce, Trey or Ford) by player number.
- Picks the ball's evil lap (see Pure Evil).
- Scores 10 for nearly every switch, and 100 for the pit targets.
- Fills fuel, lube and tires: a pit target fills its resource if it's low. All three full starts
  Green Flag, except under a red flag.
- **Tune Up:** the left inlane fills a low one, picked at random.
- Starts Green Flag with the ball if the last one ended under green, or on ball 2 if the player
  hasn't raced yet.
- Says what a plunge is, for the other modes. `shooter_lane_plunged` is the lane's switch open for
  80 ms (it bounces as a ball rolls in). `shooter_lane_rolled_back` is the ball back within 3
  seconds, having hit nothing.

The display is the view from the driver's seat. The gauges' pictures follow the levels: 2 is full,
1 is partial and 0 is empty.

Around it
---------

Modes of their own, that start with the pit:

| Mode | What it does |
|---|---|
| `loop_gate` | Opens the loop gate for the first plunge, and for each lap under green |
| `engine_sounds` | The engine starts in the shooter lane, idles, and paces the pit until the flag drops |
| `race_radio` | Who's up, radio noise, quotes and the ball save callouts |
| `progress_lights` | The inserts for the chains, multiplier, multiballs played, outlane save and shoot again |
| `skill_shots` | Backfire and Off the Line |
| `outlane_save` | The heart, and the ball it gives back |
| `awareness` | The extra ball |
| `multiplier` | 1X, 2X and 5X |
| `racing_gods` | Every third time around |
| `multiballs` | Which multiball is ready, and what starts it |
| `grand_prix_locks` | The balls locked for Grand Prix |
| `shaker` | The shaker motor |
| `replay` | The replay score, and what beating it gives |

![Fuel](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/fuel.jpeg)
![Lube](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/lube.jpeg)
![Tires](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/tires.jpeg)
