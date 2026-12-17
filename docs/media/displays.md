The displays
============

The apron
---------

A 5" HDMI LCD on the apron, 800 × 480. It's the `apron` display in `config/media.yaml`.

What's on it is a scene, a function in its mode's `scenes.py`. The colors are in `modes/shared/theme.py`. Titles are
in Still Time, like the playfield, and paragraphs and numbers are in Aldrich.

![Pit Mode](../images/screens/pit.jpg)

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
| 1986, 15, 50, 1337 | [Between games](../modes/between-games.md), then the high scores | `attract_displays` |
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
