Grand Prix Multiball
====================

    Updated 12/12/26.

3 balls, with 20 seconds of ball save: `modes/grand_prix/mode.py`. Its locks are
`modes/grand_prix_locks/mode.py`.

What every multiball shares is in `modes/multiballs/`: `mode.py` decides which one is ready and
what starts it, and `base.py` is what each is built on.

![Grand Prix Multiball](../../../images/screens/grand-prix.jpg)

![A Grand Prix jackpot](../../../images/screens/grand-prix-jackpot.jpg)

Activation
----------

1. **GRAND:** 5 hits on `s_target_save` under green light it, and then the Pot Hole locks a ball.
1. **PRIX:** 4 hits on `s_target_bonus` light it, and then the Oil Slick locks one.
1. **Backfire:** with both locked, the Backfire Hole starts the multiball.

Each lock kicks out another ball to play on with. The holes let their balls go when the player's
ball ends, but the locks still count on the next one.

When Red Line is ready, any hole starts that instead, so nothing locks. Nothing locks during a
multiball either, or with more than one ball in play. If another multiball starts with both locked,
it needs one of them back: the hole lets go, and the lock still counts.

![Backfire Hole](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/backfire.jpeg)

Shots
-----

Get the balls back into the same three holes. The ball hold is `holes` in
`modes/grand_prix/mode.py`.

1. Each ball held starts a **30 second hurry-up**, shared by the three holes. If it runs out, the
   last ball held is kicked out ("Lost position!") and it starts again for any still held.
1. The first and the second ball held are each a **Jackpot** (100,000 × the multiplier), once a
   sequence.
1. All three held is the **Super Jackpot** (500,000) instead. The holes let go, the multiplier steps
   up and the sequence starts over.
1. A drain empties every hole, and so does holding every ball that's left: there's always one to
   play.
1. However it ends, GRAND and PRIX go out, so it has to be earned again.
1. Every lap is a **Leader Bonus**: 20,000 more each lap, up to 100,000.

![The leader bonus](../../../images/screens/leader-bonus.jpg)

Lights
------

GRAND chases down, PRIX chases up and the swerve lights alternate (`grand_chase`,
`prix_chase` and `swerves` in `modes/grand_prix/shows.py`). While a hole holds a ball, its area stays lit.
