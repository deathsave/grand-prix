# Grand Prix '86: notes for agents

A 1976 Williams Grand Prix, rebuilt with [vukery](https://vukery.com). Its docs say how
everything here works; start with
[Conventions](https://vukery.com/getting-started/conventions/) and
[Modes](https://vukery.com/modes/). Moving a game from MPF: the names vukery
changed (yes or no as a question, `is_auto_launch`) are in
[Coming from MPF](https://vukery.com/getting-started/coming-from-mpf/).

```console
vuk you                 # the specs: run them before and after every change
vuk you -k scoring      # some of them
vuk what smells         # what's unused, misspelled, copied or too big: before every commit
vuk what survives       # each function broken in turn, and what no spec notices: before a release
uv run ruff check       # the code's layout
vuk me                  # play it here, simulated
vuk over --logs         # the machine's last game, played again here, with both logs
```

## Safety

- Work in development. Never start the real machine (`VUK_ENV=production`,
  `vuk us`, `--hardware`) unless you're asked to.
- Coil pulse and hold limits in `config/coils.yaml` protect the hardware.
  Don't raise one unless you're asked to.

## Where things go

- **What the game does is Python, in modes:** `modes/<name>/mode.py`, named for
  what it does, with its `scenes.py` and `shows.py` next to it. Multiballs, ball
  saves, ball holds and player variables (`player_vars`; any other is an error)
  are declared on their mode.
- **What several modes use goes in `modes/shared/`** (`theme.py` for the
  colors). A mode doesn't import from another mode: it reacts to its events, and
  asks `self.is_running("multiball")`. Modes others list together share a tag
  (`tags = "multiballs"`), which `is_running` takes too.
- **Progress toward a mode lives with that mode,** in a small mode of its own,
  not in base.
- **YAML, in `config/`, is for the hardware,** displays, sounds' settings and
  operator settings, each section in its own file. A switch, coil or light that
  isn't in the machine yet is `is_wired: false`: never make up a number.
- **Assets** are used by file name: `assets/sounds/voice/jackpot.ogg` is
  `self.play_sound("jackpot")`.

## How it's written

- A handler takes only the arguments it uses, and one decorator takes several
  names: `@on.switch("s_left_hole", "s_right_hole")`.
- No type hints in game code.
- A yes or no reads like a question: `is_`, `will_`, `can_` or `has_`, never
  `does_` (`def is_lit(self)`, `will_block=True`).
- A mode's lights (`self.light`), shows, scenes and delays end with it. Don't
  clean them up by hand. `will_outlast_mode=True` keeps a mode's last scene or
  show up until it's over.
- What a scene says is published (`self.publish`), not kept in player variables.
- A number is written once, and comments don't repeat it. The second copy of some
  steps moves to `modes/shared/`.
- Numbers have names at the top of the file (`LASTS = 15`), and a mode's
  docstring says its rule as you'd tell a player.
- One argument per line, with a trailing comma, once a call doesn't fit on one
  line. A blank line between the steps of a function. Lines of 100 at most.
- Sandi Metz's rules, which `vuk what smells` checks: a class of 100 lines of code
  at most, a function of 10 steps (statements), 4 parameters. Breaking one takes a
  `# smells fine` on its `class` or `def` line, saying why.

## Specs

- Every rule has one, in `tests/`, a file for each feature: `describe_` and
  `it_` functions that take `game`.
- `expect(...)` only, never a bare `assert`.
- Each mode's specs cover what it does on its own, started where its rule
  starts; where a spec starts is a step in `tests/playing.py`. A few whole games
  in `tests/test_a_whole_game.py` play from start to game over with switches only.
  [Testing a game](https://vukery.com/getting-started/testing/) has the
  conventions, and examples of each kind of spec.
- Fix what chance picks with `game.random(...)`. Game code picks with
  `self.machine.random`.

## Grand Prix

- **The numbers of a pair are sides: 1 is left, 2 is right,** for switches, coils
  and lights alike (`s_slingshot1`, `c_slingshot1`). If a side is wrong on the
  machine, it's the number in the config.
- **The rules are written down twice, so change both:** `docs/how-to-play.md` for
  players, and `docs/modes/` for how each one works.
- Four legacy OPP boards and a CobraPin run it, and a board of its own the score
  displays: vukery's `segment_displays:`, `display1` to `display4` (a player's
  each: `modes/shared/score_displays.py`). Other modes put things on those with
  `self.segment_display(...)`, and `modes/score_displays/` tells the board.
- What came from MPF, and what's left out, is in `MIGRATION.md`.
- `scripts/` makes sounds from what's in `misc/` (the originals, call out
  texts and reverb settings): `uv run scripts/voice_callout.py`. `misc/opp_board_config/` is the OPP boards' firmware
  setup.
