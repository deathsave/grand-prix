Lap of Luxury Multiball
=======================

2 balls, with 10 seconds of ball save, once a game: `modes/luxury/mode.py`.

![Luxury](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/luxury.jpeg)

![Lap of Luxury Multiball](../../images/screens/luxury.jpg)

![A Lap of Luxury jackpot](../../images/screens/luxury-jackpot.jpg)

Activation
----------

The Luxury chain has 10 inserts, and each is worth 10,000 in the bonus. It never empties. A step
comes from:

1. Every 6 hits of the spinner or the swerve switches, in the pit or under green (`modes/spins/`).
   With a multiplier, each hit counts that many times. What goes past 6 isn't carried over.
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

A jackpot shows the `jackpot` picture, and a super jackpot `super-jackpot`, in every multiball and
Red Line: their words are in them. Each arrives in blocks and drifts while it's up
(`assets/shaders/drift.frag`): it starts 15% bigger, so no edge shows, and turns and zooms a
little, a way the multiball picks at random. `modes/shared/drifts.py` says how far each may go
without its words leaving the display: "JACKPOT!" reaches its picture's edge, so it hardly moves.
