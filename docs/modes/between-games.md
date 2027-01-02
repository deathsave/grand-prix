Between Games
=============

Four modes run with vukery's attract mode, and stop as a game starts. Death Save's animation, the
music and the score displays' 1986 start together: at power-on as attract starts, and after a game
as it ends (`mode_final_scores_started`), once the match is over. They carry on as attract starts,
10 seconds later; only the lights wait for it.

| Mode | What it does |
|---|---|
| `tips` | The apron: Death Save's animation for 12 seconds as a game ends (or attract begins, at power-on), then the high scores for 15, then the Pit Crew's tips for 15 each. The right flipper goes on to the next, the left flipper back, and either skips the animation, to the high scores. Each slides in from the right, or from the left for the left flipper. vukery's [carousel](https://vukery.com/modes/carousels/) turns them |
| `attract_music` | The Distance, twice (its introduction only once), from the moment the animation starts, then again every 24 minutes |
| `attract_lights` | The light show, 42 seconds, over and over |
| `attract_displays` | The [score displays](../media/displays.md#the-score-displays): 1986, 15, 50 and 1337 turn up one at a time, then, as the music's drums come in (11.8 seconds), the four high scores, with the Grand Champion's blinking. Once a game's been played since the machine was turned on, its scores come first, for 20 seconds, then the high scores and its scores take turns, 10 seconds each |

![The high scores](../images/screens/attract.jpg)

Tips
----

![A tip between games](../images/screens/tip.jpg)

They're in `modes/shared/tips.py`: a title, its color, a picture and two sets of up to 4 lines
(`LONGEST` characters each, across the apron). Between games, `about` says what a mode is and how to
get to it; held in a game, `playing` says how to beat it (a tip without one says `about` there too).
The words come up one at a time.

**In a game, hold the right flipper for 3 seconds** and the tip for what's being played slides in
from the right, with a callout (the `tip_callout` pool). Let go and it slides back out. Over every
scene in a game, a hint in the top right corner says so: "Hold right flipper for mode tips." (the
`tip_hint` overlay, out of the way while the tip or the tire question is up).
It's `modes/hold_for_tip/`. Each tip lists the `modes` it explains, and the highest mode that's
running wins. Green Flag's is Under Green. Under Red has a tip of its own that only shows there.

![A tip held up during Grooveline Multiball](../images/screens/hold-for-tip.jpg)

Light Show
----------

The acts are in `modes/attract_lights/acts.py`: the signals count down, comets race with the Rev
Match lamps as their tach, a bar sweeps across, rings spread from the middle, and a finale. Each is
a function of the time and a light, and where the light is, so they move across the playfield and up
into the backbox.

The places are the dashboard's. Drag a light in `uv run vuk me` and the show follows. Only the LEDs
have colors; the other lights are on or off. The player up lights are always white, in games too:
the translite in front of them makes them cyan. Game over, tilt and shoot again aren't in it.
