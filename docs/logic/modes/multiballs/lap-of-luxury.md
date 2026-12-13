Lap of Luxury Multiball
=======================

    Updated 12/13/26.

2 balls, with 10 seconds of ball save, once a game: `modes/luxury/mode.py`.

What every multiball shares is in `modes/multiballs/`: `mode.py` decides which one is ready and
what starts it, and `base.py` is what each is built on.

![Luxury](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/luxury.jpeg)

![Lap of Luxury Multiball](../../../images/screens/luxury.jpg)

![A Lap of Luxury jackpot](../../../images/screens/luxury-jackpot.jpg)

Activation
----------

The Luxury chain has 10 inserts, and each is worth 10,000 in the bonus. It never empties. A step
comes from:

1. Every 8 hits of the spinner or the swerve switches under green. With a multiplier, each hit
   counts that many times. What goes past 8 isn't carried over.
1. Each lap.
1. Either skill shot.
1. Completing Backfire Pops.

With all 10 lit, hit `s_target_multiball` under green. One of the `luxury_start` callouts plays, then
`luxury_starting` once it's done.

![Multiball Target](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/multiball.jpeg)

Shots
-----

Six blinking inserts, collected once each in any order:

- PRIX's first and last, for `s_target_bonus` and `s_hole_prix` (the Oil Slick)
- the first Luxury insert, for `s_spinner`
- the first Grooveline insert, for `s_grooveline`
- GRAND's first and last, for `s_hole_grand` (the Pot Hole) and `s_target_save`

Each is a **Jackpot** (75,000 × the multiplier). The 6th is the **Super Jackpot** (300,000)
instead: it steps the multiplier up, and the mode ends 5 seconds later.

A jackpot shows over the `luxury-shot` picture, tinted purple. Grooveline's and Grand Prix's have
their own (`grooveline-shot`, `grand-prix-shot`), tinted with their colors.
