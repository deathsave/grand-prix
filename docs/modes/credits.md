Credits
=======

`modes/credits/mode.py`, on [vukery's credits mode](https://vukery.com/modes/built-in/credits/).

![A dollar less a quarter](../images/screens/credits-added.jpg)

The coin mech (`s_credit`) takes quarters: **50 cents a game, 3 for a dollar**, up to 30 credits. Each player takes
one.

- A quarter shows the credits until 5 seconds after the last one. Start without a credit shows "Insert Coins".

![Insert coins](../images/screens/credits-needed.jpg)

- A [match](end-of-ball.md#rev-match) is a free game for each player who matched, and a [replay](replay.md) is one too.
- Credits last through a restart.
- The high scores page says `FREE PLAY`, or how many credits there are.

Free play or credits
--------------------

It's on free play until it's changed, and stays as it was set. In
[maintenance](https://vukery.com/modes/built-in/maintenance/), go to ADJUSTMENTS, then Free play.

What it took
------------

Maintenance's AUDITS has the money, the quarters, and the paid and free games. RESET EARNINGS starts them over
once the cash box is empty. On the computer, `uv run vuk what audits` prints them.

In development, `c` on the keyboard drops a quarter in.
