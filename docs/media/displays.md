The displays
============

The apron
---------

A 5" HDMI LCD on the apron, 800 × 480. It's the `apron` display in `config/media.yaml`.

What's on it is a scene, a function in its mode's `scenes.py`. The colors are in `modes/shared/theme.py`. The
biggest titles are in Still Time, like the playfield and the backbox; everything else, the high score entry
included, is in Jersey 10 (`READABLE`), a pixel font, whose L doesn't look like a Z. Every word has a
shadow, `SHADOW` pixels down and to the right, so it stands out over a picture of many colors:
`pixel_text(...)` and `title_text(...)` make them.

![Pit Mode](../images/screens/pit.jpg)

**Every background is in blocks** (`PIXEL` pixels of its picture across each), so the apron looks like 1986:
it's in blocks in its file, and `pixelated(picture)` in `modes/shared/pixels.py` draws it with
`assets/shaders/pixelate.frag` on the same grid, which is how a scene arrives. The mirrors, the mirror's
frame, the corner and the countdown's flags are in blocks in their files too: `uv run
scripts/pixelate_images.py` makes every whole-display picture from its original in
`misc/image-originals/`, always as a PNG, whose blocks stay one color. Run it again after changing
`PIXEL`, or after replacing one of those pictures (its original first), then
`scripts/optimize-images.sh`, which doesn't dither, so the blocks stay flat. Words, the gauges, the
mirror's frame and the game's name (`the_car()`, over the splash) stay sharp.

**A mode's scene arrives:** its pictures come in as big blocks, at random, over what was on the apron, then
halve and halve again down to the apron's blocks, in half a second. Then the scene takes over, words and all.
A mode calls `arrive(self, scene, pictures)` (`modes/shared/arrivals.py`) where it would call `show_scene`,
and `leave(self, scene)` where it would remove one that may still be on its way; the `arrivals` mode draws
them. The pit, Backfire Pops, the multiballs, the red flag, Pure Evil, the pit stop, Tire Change, the lap
record, the extra ball and a ball locked arrive. Green Flag doesn't: the countdown is how it starts. Jackpots
don't either, so they land with their callouts, and nor do vukery's own scenes (the Racing Gods, the bonus,
Rev Match). The Pit Crew's tips only slide, between games and in one: an arrival goes under a held tip.

**Green Flag moves:** the track streaks toward where the road meets the sky, and surges every few seconds
(`assets/shaders/track.frag`). The car in the mirror shakes, drifts nearer and goes in and out of focus
(`rear_view.frag`). Both shake with the same road, so they feel like one car. In the pit, it all holds still.

The score displays
------------------

Four 7-digit MyPinballs displays in the backbox, a player each. They show 0 to 9 and blanks, and can blink.
They're vukery's [segment displays](https://vukery.com/devices/segment-displays/), `display1` to `display4`
(`config/media.yaml`). `modes/score_displays/` shows the scores and tells the board what each display shows, and
other modes put things over the scores with `self.segment_display`, at their own priority. The highest of these
shows:

| What | When | Where |
|---|---|---|
| 666 | [Pure Evil](../modes/pure-evil.md): on the three that aren't the player's, each at its own pace | `pure_evil` |
| 3, 2, 1 | [Off the Line](../modes/green-flag.md)'s start tree, on all four | `green_flag` |
| The match's spin | A game ends: every digit runs up and down with the revs, then settles on the match number. Then the scores, with whoever matched blinking | `rev_match` |
| 1986, 15, 50, 1337 | [Between games](../modes/between-games.md), then the high scores, or the last game's scores and the high scores in turn | `attract_displays` |
| The winner | A game for more than one ends: the best score blinks | `score_displays` |
| A roll-up | 20,000 points or more at once: the score counts up to its new total in 0.6 seconds | `score_displays` |
| The scores | A game. Whoever's up has theirs blinking until they score | `score_displays` |

They're on an Arduino Uno, found by its USB ID (`usb_id: 2341:0043` in `config/hardware.yaml`), so no udev
rule is needed. **The game won't start without it**, and says so. `VUK_LOG=debug` logs every command. `vuk me`
draws them in its backbox, over the white windows, blinking as the board does.

Taking the pictures again
-------------------------

The display's pictures in these docs are drawn by the game itself, 640 wide. After changing a screen:

```console
uv run python scripts/screenshots.py              # all of them
uv run python scripts/screenshots.py pit bonus    # only some
```

It needs `ffmpeg`.
