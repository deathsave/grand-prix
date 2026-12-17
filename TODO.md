TODO
====

Gameplan
--------

In order, each one tested before the next:

1. ~~Bugs and quick fixes~~ (done: Red Line's reset and ready lamp,
   Pure Evil kept out of Red Line, Grooveline's 10s ball save, pit
   sounds only when low, flashing the low pit inserts, the cleanup)
2. ~~Scoring~~ (done: the rebalance, Backfire's multiplier step, super
   jackpots stepping the multiplier, Grand Prix's leader bonus; its
   callout is in step 3)
3. ~~Synth callouts~~ (done: required lube, Smooth Sailing, "Red
   flag!" (the `red_flag` pool, for step 4), the leader bonus)
4. ~~Under Red (red flag) mode~~ (done)
5. ~~End of ball bonus~~ (done: the multiball lines, only the lines
   that were touched, skipping with both flippers, the results board)
6. ~~Chimes and shaker~~ (done: super jackpots roll the chimes 3 times
   then the callout, with the overlay up throughout; the Red Line
   heartbeat in the shaker)
7. ~~Match animation on the segment displays~~ (done)
8. ~~High score: Red Line shifts category~~ (done: Shift Champ)
9. ~~Sounds: Luxury cash and coins (with the pops paying more)~~ (done)
10. Hardware (you): the tilt / coin door / service bank, the outlane
    switches, the loop gate servo, the tach experiment, then design
    (plastics, backglass)
11. Bug: xubuntu booted to the lock screen. it seems to do this
    every so often randomly.
12. Multiplier needs a more in your face callout and/or paird with a slide
    and/or a light show with those lamps.
13. The delay of start working after switching credits to freeplay should be
    shorter - 2s?

Integration Tests
-----------------

- More full games in `tests/integration/test_full_games.py` as the game
  grows (it has: the whole race to Red Line, stacked multiballs after a
  pit stop and a drain, two players, a tilt in a multiball, the Racing
  Gods). Ideas: Pure Evil (with PURE_EVIL on), winning Grand Prix and
  Red Line's checkered flag, the match and high score in a 4 player
  game, credit play running out of credits

Design
------

- Plastics art / simple vinyl / checkered flags?
- Backbox plexi backglass

Scoring (variable player)
-------------------------

- Revisit the numbers after playtesting on the machine

Sounds
------

- Steve recordings for the synth stand-ins: required lube (`lube`),
  Smooth Sailing (`smooth_sailing`), Red flag (`red_flag`), Leader bonus
  (`leader_bonus`), Tune Up (`tune_up`), the ball saves (`ball_saves`),
  the Racing Gods' blessings (`racing_gods_*`)

- Voices for the Racing Gods: three gods deciding every random event
  (every 3 laps, `modes/green_flag/config/random_event_player.yaml`),
  each with their own distinct voice (e.g. via scripts/voice_callout.py's
  pitch / harmony / robot settings and scripts/reverb.py) and maybe a
  signature sound before they speak, so players learn who's deciding
  their fate:
  - The good god: Smooth Sailing (`smooth_sailing`) and the blessings
    (`racing_gods_*`)
  - The bad god: the wreck (`red_flag`) and bad luck (`bad_luck_*`)
  - The neutral god: the wear and tear (the pit's required fuel / lube
    / tires callouts), just the cost of racing
  - (and a name for each)

Segment Displays
----------------

- Check on the machine (the start tree, count-ups, Pure Evil's 666s and
  the winner's blink are in `code/segment_displays.py`): that a blank
  mid-text (Pure Evil's `666 666`) shows as a blank digit, and that the
  count-ups (about 13 updates a second for 0.6s) keep up

Mechs
-----

- Tachometer / Voltage Meter experiment
- Shaker Motor show(s) (the spinner, multiball starts, jackpots, super
  jackpots, skill shots, replays, the Under Red crash, Backfire Pops and Red
  Line's heartbeat shake it now)
- Top-left loop gate / servo
- Wire the service switches (the tilt and coin mech on that bank work
  now; `s_service_*` are commented out in `config/common/switches.yaml`)

Hardware
--------

- `s_trough1` (0-3-26, at the trough's eject end) never changes state:
  0 changes in any session since Nov 20, still after the screw fix,
  while `s_trough2` / `s_trough3` change dozens of times a session.
  It's type NC, so an open circuit reads as "ball here" all the time.
  That throws MPF's ball count off ("Received unexpected ball" in the
  trough): an extra ball fed and auto launched, a ball ending early,
  and a black screen for up to ~40s after a game while MPF searches
  for a ball it thinks is missing. Check its wire, connector / crimp
  and the switch (or opto). Test: lift the ball off that spot in
  attract and watch the log for `s_trough1`
- The left inlane / outlane (`s_inlane1` 0-2-26, `s_outlane1` 0-2-27)
  fire together (774 times, vs 104 / 196 alone) and often with no ball,
  right after a coil fires: bridged inputs or a shared common. Until
  fixed they're not `playfield_active` (they faked launches and shut
  the loop gate); add the tag back once they're fixed. They now also
  matter for the game: the left outlane uses the outlane save (kicking
  out another ball) and the left inlane is Tune Up, so a phantom hit
  would trigger those too. (Right now neither switch registers at
  all)
- The shooter lane switch is sensitive: it opens for 0.3-0.7s with the
  ball still in the lane (the debounce covers short bounces only)
- Segment display 4 needs solder work
- The GRAND "A" lamp (`l_grand3`, 0-1-22) probably needs its connector
  checked
- Possible bug, needs more confirmation: a player-up lamp stayed on the
  previous player into the next player's ball (seen 2026-11-22: player
  2's lamp still lit while player 3 was up, until partway through the
  ball), so it looked like the wrong player was up. The game took the
  turns in order, and the lamp is set on `ball_starting`, before the
  ball's fed (`config/common/info_lights.yaml`; checked locally). Likely
  an LED update to the second OPP board (the player-up lamps are on its
  LED chain, 1-0-40 to 43) that was dropped or late. If it happens
  again, note the time and player; to catch it, turn `opp: debug: true`
  on for a session (`config/production/xubuntu.yaml`) to log every LED
  update, then back off
