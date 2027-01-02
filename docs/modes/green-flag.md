Green Flag Mode
===============

The main mode, `modes/green_flag/mode.py`: the laps, and what they score. Four small modes run
with it, each in its own folder: `countdown` (the race's start), `wear_and_tear` (what sends the
car back to the pit), `chain_targets` (the GRAND and PRIX targets, and Grooveline's chain lights)
and `race_sounds` (the track's sounds and the crowd).

![Green Flag Mode](../images/screens/green-flag.jpg)

Activation
----------

1. Fuel, lube and tires all full, in the pit.
1. The Backfire [skill shot](#skill-shots).
1. Completing [Backfire Pops](backfire-pops.md).
1. The Pot Hole, under a red flag.
1. With the ball, if the last one ended under green, or on ball 2 for a player who hasn't raced yet.
   The ball waits on the grid: the countdown starts when the player hits a flipper (or plunges). A
   flip counts once the ball has been in the shooter lane a second (`ON_THE_GRID_FOR`), so one
   left over from the last ball or its bonus doesn't start it.

It ends when a resource runs out, by bad luck, or for a red flag. During a multiball nothing runs
out: wear still takes a level off, but not the last one, so there's no pit stop until it's over.

Laps
----

1. The spinner (`s_spinner`) is the start/finish line, and turn 1. It opens the loop gate.
1. The ball comes around through the Grooveline lane (`s_grooveline`): turn 2. Every pass
   `whoosh`es, turn 2 or not (not in Red Line, which makes its own sounds).
1. Back over the spinner: that's a lap, and the start of the next.

Each shows on the apron for a second (the `turn` scene, `TURN_FOR`): "Turn 1", "Turn 2", then
"Lap 3 complete!" (a good lap shows its own scene instead), so a player knows the lane counted.

A spinner pass spins it many times: only a spin after the Grooveline lane, or after a second
without one (`NEW_PASS`), crosses the line. A pass that starts under half a second after the
Grooveline lane (`AROUND_FOR`) doesn't count for laps, however long it spins: the lap waits for the
next pass. Its spins still count for Luxury.

A lap scores 25,000 (× the multiplier, and × 2 on [softs](pit.md#hards-or-softs)), and steps
Grooveline and Luxury. Every pass through the Grooveline lane steps Grooveline too, so a lap steps
it twice. 10 pop bumper hits also count as once around (`POPS_A_LAP`): they step both chains,
without the lap's points.

Each lap is timed, from crossing the line to crossing it again:

| Time | |
|---|---|
| under 10 seconds (`GOOD_LAP`) | a good lap: a `compliment`, 5,000 × the multiplier, and the `good_lap` scene with its time. Two in a row light 2X |
| over 30 seconds (`SLOW_LAP`) | a `diss` |

The fastest lap is kept for the high scores, and a lap that beats the record says so (see
[the Lap Record](end-of-ball.md#high-scores)).

The chains
----------

The counts are in `modes/shared/chains.py`, as player variables: `luxury_chain` and so on. They carry over from ball to ball:

| Chain | Full at | What fills it | What it's for |
|---|---|---|---|
| `grooveline` | 10 | laps, and each pass through the Grooveline lane, under green | Grooveline Multiball |
| `luxury` | 10 | laps, every 6 spins or swerves (in the pit too: `spins`), skill shots, Backfire Pops | Lap of Luxury, and the bonus |
| `grand` | 5 | `s_target_save` | the Pot Hole's lock, and the outlane save |
| `prix` | 4 | `s_target_bonus` | the Oil Slick's lock |
| `awareness` | 4 | `s_target_bonus`, with PRIX lit | the extra ball |

The spinner plays the three chimes in turn. All three sound together, with the shaker, when the
spins earn a Luxury step.

The Racing Gods
---------------

Every third time around (every 2nd on [softs](pit.md#hards-or-softs)), `modes/racing_gods/mode.py`
picks one of these: its `fate`, a [mystery](https://vukery.com/modes/mystery/) that decides at once, with these odds in its weights:

| Chance | What happens |
|---|---|
| 20% each | fuel, lube or tires wears down a level |
| 14% | all three do |
| 8% | smooth sailing: nothing |
| 3% each | Safety Car (a 15 second ball save), Heart of a Champion (the outlane save; Sponsor Money if it's lit already), Sponsor Money (25,000), Slipstream (2X) |
| 5% | a red flag ([Red Flag](under-red.md)), but not during a multiball |
| 1% | bad luck: the flippers die, the inserts go red, and the ball drains |

They take 5 seconds to decide, like a wheel: their gifts' pictures slide past on the apron,
each ticking as it arrives, a blur for a couple of seconds, then braking to a stop. Nothing
happens until they land. What they land on slides in and stays up for 3 seconds, with its
callout as it arrives: Smooth Sailing, the Safety Car, Heart of a Champion, Sponsor Money,
the Slipstream, fuel, lube and tires wearing out, all three at once, and bad luck (a wreck)
have pictures, and a multi-car wreck brings up [Red Flag](under-red.md)'s own slide. Only a wreck during a
multiball, which brings no red flag, lands as MYSTERY
(`modes/racing_gods/scenes.py`, `assets/images/mystery-*.png`).
When the Safety Car gives a drained ball back, its own picture is up for 2 seconds
(`safety-car-ball-save`).

Stopping [Pure Evil](pure-evil.md) wears one down too, picked at random: it posts
`pure_evil_beaten` as its drop target is knocked down. The coil lowering the target costs nothing.

Skill shots
-----------

Both pay 25,000 and a Luxury step (`modes/skill_shots/mode.py`). Both are for the ball's
initial launch only: a later plunge on the same ball (a ball save's, a multiball's shoot again, the
outlane save's, a multiball's added ball) lights neither, and isn't late. A plunge that rolls back
(`ball_rolled_back`) isn't the launch, so the next one still is.

**Backfire:** a ball plunged from the pit, on any ball, has 7 seconds to get into the Backfire Hole,
hitting one other playfield switch at most on the way (vukery's `SkillShot`, `hits_before=1`). It fills everything, and the green flag drops. The swerve lights swing toward the hole while
it's open.

### Off the Line

Each green flag starts `under_green` (`modes/countdown/shows.py`): the chimes and signal lights count down
with "Get Ready" (over the start line, `off-the-line`, darkened), 3, 2, 1 and "Race!" on the display. A plunge within about half a second of the
final ding is Off the Line. Still in the lane when it closes? You'll hear about it.

![The countdown](../images/screens/countdown.jpg)

![Off the Line](../images/screens/off-the-line.jpg)
