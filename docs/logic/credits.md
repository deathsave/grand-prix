Credits
=======

    Updated 11/22/26 by unrared.

**Not in the vukery version yet:** this page describes the MPF one.

MPF's built-in `credits` mode (in `./config/common/modes.yaml`), set up in
`./config/common/credits.yaml`:

- The coin mech (`s_credit`) takes quarters: 50 cents a game, 3 for a dollar,
  up to 30 credits.
- Free play is the default. Start + the physically right flipper (the switch
  tagged `left_flipper`, `s_flipper1`: the tags are swapped relative to the
  buttons), held 2s, toggles between free play and credit play
  (`free_play_toggle` in `./config/common/combo_switches.yaml`, which posts
  `toggle_credit_play`). MPF saves it (the `free_play` setting), so it survives
  a restart. (Start + the physically left flipper, tagged `right_flipper`, is the shutdown
  combo.) For 5s
  after it toggles, start doesn't start a game or add a player, since attract
  starts a game when start is let go
  (`./modes/credits/code/credits.py`).
- The display says CREDIT PLAY or FREE PLAY when it toggles, and INSERT COINS
  when start is pressed without enough.
- A coin shows `credits_slide` (the credits over the dimmed splash, the
  pricing and PRESS START) until 5s after the last one.
- The attract splash shows FREE PLAY or CREDITS n, bottom right
  (`credits_splash`).
- A match (`match_has_match`) is a free credit for each player who matched
  (`events` in `./config/common/credits.yaml`). MPF only listens for credit
  events in credit play, so there's nothing to award on free play.
- `c` on the keyboard drops a quarter in (development).

`./modes/credits/code/credits.py` fixes MPF's mode: it only worked out the
credit units (quarters per game) and pricing tiers when it started in credit
play, so switching from free play left them unset (games started without
coins, and a coin divided by zero). They're worked out whenever credit play is
turned on.
