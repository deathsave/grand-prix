Shows
=====

A show is a Python function in the `shows.py` of the mode that plays it. It can run the lights, the three chimes
and the shaker, and post events.

| Where | What |
|---|---|
| `green_flag` | the countdown as the green flag drops, the lap chaser, and the Grooveline inserts once they're full |
| `skill_shots` | the swerve lights swinging toward the Backfire Hole, and Off the Line's chimes |
| `multiballs` | the super jackpot's chimes, and what the multiballs share |
| `grand_prix`, `luxury` | each one's own lights |
| `under_red` | the pit inserts chasing red toward the Pot Hole |
| `results_board` | the bonus, counting down |
| `rev_match` | the backbox as a tach |
| `race_radio`, `replay` | chimes, as a player joins and for a replay |
| `shaker` | the shaker motor |
| `attract_lights` | [the light show between games](../modes/between-games.md#light-show) |

The inserts that show a player's progress aren't shows. They're the `progress_lights` mode: see
[Lights](../machine/lights.md).
