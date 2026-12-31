End of Ball, End of Game
========================

Bonus
-----

`modes/bonus/` is vukery's bonus: its entries say what pays, and its steps, overridden, are the
results board it looks and sounds like. The board goes over a picture picked at random from those
with no words in them (`WORDLESS`, `modes/shared/backgrounds.py`), darkened.

| Line | Points |
|---|---|
| Luxury | 10,000 for each insert lit this ball |
| Laps | 5,000 for each lap this game |
| Multiballs | 10,000 for each one played this ball |
| Super Jackpots | 30,000 for each one completed this ball |

Laps are the hard part, so they count the whole game so far, and pay again every ball. The other lines
are only that ball's: `multiballs` counts them (`luxury_lit`, `multiballs_played`,
`multiballs_completed`), from 0 as each ball starts. Only what was earned gets a line, 4 seconds apart, then the total goes to the score. A ball that
earned nothing has no bonus. The Luxury inserts go out one a second, each to five quick
chimes and a breath, as the 1976 game's bonus did, and the bonus waits for the last one. Both flippers together hurry it along. A tilted ball has none.

![The results board](../images/screens/bonus.jpg)

High Scores
-----------

`modes/high_score/mode.py`: the Grand Champion and three places, the Laps Champ, the Shift Champ
(Red Line's shifts) and the Lap Record (`best_lap`, in milliseconds: the lowest wins, as `reverse_sort`
says, and it reads `7.9 s`). The flippers pick a letter and Start takes it. After the letters come
BACK, which takes the last one off, and END; once three are in, it waits on END, so a wrong letter can
still be undone. Nobody's the Laps or the Shift
Champ, or has the Lap Record, to begin with: the first lap, or shift, takes it.

`modes/lap_record/mode.py` keeps each player's `best_lap`. A lap faster than the record the game started
with shows the `lap_record` scene, with its time and whose record fell, plays a `fly_by` and posts
`lap_record_broken`. Then that lap is the one to beat, for everyone in the game. With nobody on the table
yet, there's nothing to beat.

Rev Match
---------

`modes/rev_match/mode.py`. The backbox's match lamps are a tach: it revs to the red line twice, then
settles on the match number. Each different number the players have has a 10% chance of coming up.
Whoever matched is called out by name. On credit play each of them gets a [credit](credits.md); on free play it's for show.

Tilt
----

`modes/tilt/mode.py`: "Danger", "Danger, Danger", then tilt. The bob's switch going active again within half a
second is the same warning, and the next ball waits until it's been still for 5 seconds.
