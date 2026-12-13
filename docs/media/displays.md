The display
===========

A 5" HDMI LCD on the apron, 800 × 480. It's the `apron` display in `config/media.yaml`.

What's on it is a scene, a function in its mode's `scenes.py`. The colors are in `modes/pit/theme.py`. Titles are
in Still Time, like the playfield, and paragraphs and numbers are in Aldrich.

![Pit Mode](../images/screens/pit.jpg)

The four MyPinballs score displays in the backbox aren't driven yet.

Taking the pictures again
-------------------------

The display's pictures in these docs are drawn by the game itself, 640 wide. After changing a screen:

```console
uv run python scripts/screenshots.py              # all of them
uv run python scripts/screenshots.py pit bonus    # only some
```

It needs `ffmpeg`.
