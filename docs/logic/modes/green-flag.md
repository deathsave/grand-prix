Green Flag Mode
===============

    Updated 12/13/26.

The main mode, `modes/green_flag/mode.py`.

![Green Flag Mode](../../images/screens/green-flag.jpg)

Activation
----------

1. Fuel, lube and tires all full, in the pit.
1. The Backfire skill shot.
1. Completing Backfire Pops.
1. The Pot Hole, under a red flag.
1. With the ball, if the last one ended under green, or on ball 2 for a player who hasn't raced yet.

It ends when a resource runs out, by bad luck, or for a red flag.

Laps
----

1. The spinner (`s_spinner`) opens the loop gate.
1. The ball comes around to the Grooveline lane (`s_grooveline`): that's a lap.

A lap scores 5,000 (× the multiplier), and steps Grooveline and Luxury. 20 pop bumper hits also
count as once around: they step both chains, without the lap's points.

The chains
----------

The counts are in `modes/green_flag/chains.py`. They carry over from ball to ball:

| Chain | Full at | What fills it | What it's for |
|---|---|---|---|
| `grooveline` | 10 | laps | Grooveline Multiball |
| `luxury` | 10 | laps, every 8 spins, skill shots, Backfire Pops | Lap of Luxury, and the bonus |
| `grand` | 5 | `s_target_save` | the Pot Hole's lock, and the outlane save |
| `prix` | 4 | `s_target_bonus` | the Oil Slick's lock |
| `awareness` | 4 | `s_target_bonus`, with PRIX lit | the extra ball |

The spinner plays the three chimes in turn. All three sound together, with the shaker, when the
spins earn a Luxury step.

The Racing Gods
---------------

Every third time around, `modes/racing_gods/mode.py` picks one of these (`FATES`):

| Chance | What happens |
|---|---|
| 20% each | fuel, lube or tires wears down a level |
| 14% | all three do |
| 8% | smooth sailing: nothing |
| 3% each | Safety Car (a 15 second ball save), Sponsor Money (25,000), Slipstream (2X), Lucky Charm (the outlane save) |
| 5% | a red flag (see `under-red.md`), but not during a multiball |
| 1% | bad luck: the flippers die, the inserts go red, and the ball drains |

The drop target (`s_disqualifier`) wears one down too.

Off the Line
------------

Each green flag starts `under_green` (`modes/green_flag/shows.py`): the chimes and signal lights count down
with "Get Ready", 3, 2, 1 and "Race!" on the display. A plunge within about half a second of the
final ding is Off the Line (`modes/skill_shots/mode.py`): 25,000 points and a Luxury step.

![The countdown](../../images/screens/countdown.jpg)

![Off the Line](../../images/screens/off-the-line.jpg)
