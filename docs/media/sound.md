Sound
=====

Every file in `assets/sounds/` plays by its name, without the extension. Its folder is its track, and numbered
files are a pool: `rev1` and `rev2` play as `rev`, picked at random.

| Track | What's on it |
|---|---|
| `voice` | the call outs, one at a time. The music makes way for them |
| `effects` | the car, the track and the switches |
| `music` | one song at a time |
| `ambience` | the pit and the crowd |
| `chimebox` | recorded chimes |

The tracks are set up in `config/media.yaml` (`music: volume:` turns every song up or down), and the few sounds that need a setting are in `config/sounds.yaml`.

Each mode with music declares it (`music = Music("groove_thing")`), and only the highest running mode's is
heard: a multiball's takes over from the race's `blinding_lights`, which comes back 6 seconds after it ends.
Red Line has none (`Music()`), so it's quiet.

What a switch sounds like is in its mode's `sounds` table, and only the highest running mode's is
heard: the race's track sounds (Green Flag) replace the pit's bell, Luxury's coins replace the
race's pop notes, and Red Line quiets them all, as it makes its own.

`the_distance`, `favourite_game` and `groove_thing` have a `loop_start_at`: each time around goes back to
there, so the introduction is only heard once.

Nine pools play every sound they have before repeating one, like `rev` and `player_up`: they're in `sound_pools:`,
as `random_force_all`. The others pick at random.

The engine and the radio
------------------------

Two modes make the sounds that run through the whole game. `engine_sounds` starts the car in the shooter lane and
paces the pit until the green flag drops. Starting crossfades into idling, and each sound fades out as it stops.
`race_radio` calls the driver up, hisses from the plunge to the end of
the ball, and says when a ball is saved.

Making the call outs
--------------------

The synth call outs are made from text. `misc/voice-callouts.yaml` lists the voice, then each file's name and what
it says. `scripts/voice_callout.py` says each one with macOS `say`, then compresses it, crushes it and matches its
loudness to the rest. Each one's name is the sound's, as the game plays it: it writes `assets/sounds/voice/<name>.ogg`,
and a new one plays as soon as it's there. The scripts need ffmpeg, and uv installs what else each one needs.

```console
uv run scripts/voice_callout.py                                 # all of them
uv run scripts/voice_callout.py jackpot tilt1 --play            # some, and hear them
uv run scripts/voice_callout.py jackpot --voice Ralph --play    # try another voice
uv run scripts/voice_callout.py add hole_lost "Lost position!"  # a new one
```

The recorded voices go through `scripts/voice_crush.py`, from untouched copies of the same name in
`misc/voice-originals/`. Both bring every call out to the same loudness, -15 LUFS, with peaks limited to -1 dBFS.

Steve's recorded call outs were made on toy walkie-talkies on purpose, which is shrill, so they play 40% quieter than
the synth ones: `config/sounds.yaml` tags each one `*steve`, a volume of 0.3 (a sound's is 0.5). A new recording gets
the tag too.

Reverb
------

`scripts/reverb.py` makes reverbed copies of the sounds listed in `misc/reverb.yaml`, from the originals in
`misc/sound-originals/`. A looped one has its end blended into its start, so it has no seam. Loops are written as
`.wav`, since an `.ogg` can click there.

Red Line uses them: its breathing, its heartbeat (made by `scripts/heartbeat.py`) and the crowd.
