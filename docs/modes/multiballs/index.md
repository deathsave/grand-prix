Multiballs
==========

| Multiball | Balls | Ball save | What lights it | What starts it |
|---|---|---|---|---|
| [Grooveline](grooveline.md) | 2 | 10 s | 10 laps | the multiball target |
| [Lap of Luxury](lap-of-luxury.md) | 2 | 10 s | 10 Luxury steps | the multiball target, once a game |
| [Grand Prix](grand-prix.md) | 3 | 20 s | GRAND and PRIX, and a ball locked for each | the Backfire Hole |
| [Red Line](red-line.md) | 3 | 60 s | playing the other three | any hole |

The multiball lamp blinks under green while one that isn't Grand Prix is ready.

Two at once
-----------

Only one runs at a time. If Grooveline and Lap of Luxury are both ready, the target starts Lap of Luxury,
and Grooveline starts the moment it's over, if the ball's still in play.

How they're built
-----------------

`modes/multiballs/mode.py` decides which one is ready and what starts it, and `modes/shared/multiballs.py` is what
each one is built on: the lights and the jackpot scenes. Each declares its own music (`Music`).

A multiball counts as **played** once it ends. That's what Red Line needs, and what the
[bonus](../end-of-ball.md#bonus) counts. One with a super jackpot (Red Line's is the Checkered Flag) is
**completed**, which pays more.
