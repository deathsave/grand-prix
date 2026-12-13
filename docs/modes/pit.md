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
- **Tune Up:** the left inlane fills a low one, picked at random. It's off on the machine for now: see
  [Switches](../machine/switches.md#the-left-lanes).
- Saves the ball: 10 seconds from the first thing it hits, and 2 more of grace.
- Starts Green Flag with the ball if the last one ended under green, or on ball 2 if the player
  hasn't raced yet.
- Says what a plunge is, for the other modes. `shooter_lane_plunged` is the lane's switch open for
  80 ms (it bounces as a ball rolls in). `shooter_lane_rolled_back` is the ball back within 3
  seconds, having hit nothing.

The display is the view from the driver's seat. The gauges' pictures follow the levels: 2 is full,
1 is partial and 0 is empty.

The modes that start with the pit and run alongside it are in [the list of modes](index.md#every-mode).

![Fuel](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/fuel.jpeg)
![Lube](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/lube.jpeg)
![Tires](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/tires.jpeg)
