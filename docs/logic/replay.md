Replay
======

    Updated 12/13/26.

![Replay!](../images/screens/replay.jpg)

`modes/replay/mode.py`. A player whose score passes the replay score gets one, once a game: an extra
ball on free play, or a credit (there's no credits mode in the vukery version yet, so for now it's
always free play). The chimes roll down twice, "Replay!" is called out and shown for 3 seconds.

The replay score sets itself, after each game:

- Someone got a replay: it's 1.5x their final score (the best of them, if more than one did).
- 50 games in a row without one: it's halved.
- It starts at 500,000, is rounded to the nearest 10,000, and is never below 150,000.

It's saved on the machine, in the `replay_score` and `replay_games_without` machine variables.
