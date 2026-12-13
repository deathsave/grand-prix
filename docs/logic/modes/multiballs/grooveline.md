Grooveline Multiball
====================

    Updated 12/12/26.

2 balls, with 10 seconds of ball save: `modes/grooveline/mode.py`.

What every multiball shares is in `modes/multiballs/`: `mode.py` decides which one is ready and
what starts it, and `base.py` is what each is built on.

![Grooveline Multiball](../../../images/screens/grooveline.jpg)

![A Grooveline jackpot](../../../images/screens/grooveline-jackpot.jpg)

Activation
----------

10 laps, over any number of balls, fill the Grooveline chain (20 pop bumper hits count as one). The
inserts run and the multiball lamp blinks. Then hit `s_target_multiball` under green.

If Lap of Luxury is ready too, it plays first, and Grooveline starts the moment it's over.

![Multiball Target](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/multiball.jpeg)

Shots
-----

They're on the left, and their lamps blink:

- `s_grooveline`, the Grooveline lane
- `s_target_multiball`
- `s_hole_grand` (the Pot Hole) or `s_target_save` (the target below it)

Each hit lights the next insert from the bottom up, and is a **Jackpot**: 30,000, then 5,000 more
each time, up to 70,000 for the 9th (× the multiplier).

The 10th is the **Super Jackpot** (250,000) instead. It steps the multiplier up until the multiball
ends.
