End of Ball, End of Game
========================

Bonus
-----

`modes/bonus/mode.py` says what pays, and `modes/results_board/` is what it looks and sounds like.

| Line | Points |
|---|---|
| Luxury | 10,000 for each insert lit |
| Laps | 1,000 each |
| Multiballs | 10,000 for each one played |
| Super Jackpots | 30,000 for each one completed |

Each ball's bonus counts the whole game so far, so what you build early pays again every ball. Only
what was earned gets a line, 4 seconds apart, then the total goes to the score. A ball that
earned nothing has no bonus. The Luxury inserts go out one a second, each to five quick
chimes and a breath, as the 1976 game's bonus did, and the bonus waits for the last one. Both flippers together hurry it along. A tilted ball has none.

![The results board](../images/screens/bonus.jpg)

High Scores
-----------

`modes/high_score/mode.py`: the Grand Champion and three places, the Laps Champ, and the Shift Champ
(Red Line's shifts). The flippers pick a letter and Start takes it. Nobody's the Laps or the Shift Champ to
begin with: the first lap, or shift, takes it.

Rev Match
---------

`modes/rev_match/mode.py`. The backbox's match lamps are a tach: it revs to the red line twice, then
settles on the match number. Each different number the players have has a 10% chance of coming up.
Whoever matched is called out by name. On credit play each of them gets a [credit](credits.md); on free play it's for show.

Tilt
----

`modes/tilt/mode.py`: "Danger", "Danger, Danger", then tilt. The bob closing again within half a
second is the same warning, and the next ball waits until it's been still for 5 seconds.
