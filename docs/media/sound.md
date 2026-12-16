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

!!! warning "The tools still write to the old folders"
    `bin/voice-callout`, `bin/voice-crush`, `bin/cash` and `bin/attract-lights` were made for the game's old layout,
    and write to `sounds/preload/` and `shows/`. Until they're updated, a new sound has to be moved to its track's
    folder in `assets/sounds/` by hand, with underscores in its name.

The synth call outs are made from text. `misc/voice-callouts.yaml` lists the voice, then each file's name and what
it says. `bin/voice-callout` says each one with macOS `say`, then compresses it, crushes it and matches its loudness
to the rest.

```console
bin/voice-callout                                 # all of them
bin/voice-callout jackpot tilt1 --play            # some, and hear them
bin/voice-callout jackpot --voice Ralph --play    # try another voice
```

The recorded voices go through `bin/voice-crush`, from untouched copies in `misc/voice-originals/`. Both bring every
call out to the same loudness, -15 LUFS, with peaks limited to -1 dBFS.

Steve's recorded call outs were made on toy walkie-talkies on purpose, which is shrill, so they play 40% quieter than
the synth ones: `config/sounds.yaml` tags each one `*steve`, a volume of 0.3 (a sound's is 0.5). A new recording gets
the tag too.

Reverb
------

`bin/reverb` makes reverbed copies of the sounds listed in `misc/reverb.yaml`, from the originals in
`misc/sound-originals/`. A looped one has its end blended into its start, so it has no seam. Loops are written as
`.wav`, since an `.ogg` can click there.

Red Line uses them: its breathing, its heartbeat (made by `bin/heartbeat`) and the crowd.
