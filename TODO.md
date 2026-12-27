TODO
====

At the shop next
----------------

Run UPDATE in maintenance first: it needs `v0.3.75` or later. Tick each one
off, or note the time if it misbehaves, so `vuk over --logs` can find it.

Maintenance and the start button:

- [x] In attract, hold both flippers, then start, for 2 s: the menu opens, no game starts
- [x] The same with start first, then both flippers: the menu opens, no game starts
- [ ] Hold all three, but let go before 2 s: nothing happens, no game starts (Dec 22: a game
      started, but the left flipper never registered: test again once it's fixed)
- [ ] Mid-game, the combo: the game ends, the menu opens, the playfield goes quiet and dark
      (no music, light show or whooshes on the flippers). Try it under green too: before
      v0.3.67 that took the game down (vukery 0.2.10)
- [ ] Both flippers together back out of the menu: attract comes back, music and lights
- [ ] Start, let go: a game starts as it's let go. Again during ball 1: a player joins
- [ ] In ADJUSTMENTS, switch to free play, leave, press start: a game starts at once

The apron:

- [ ] The countdown's flags, the multiballs' pictures and the tips' Death Save video look as
      sharp as before: v0.3.69 made them the apron's size (`vuk what weighs --trim`)
- [ ] Memory in attract, for `vuk what weighs` (it says 858 MB): `free -m` over SSH, and
      `/proc/meminfo`'s Slab, PageTables and KernelStack, for what the system takes

The playfield:

- [ ] Every pass through the Grooveline lane whooshes, the first trip off the plunge too
- [ ] A lap still shows Turn 1, Turn 2 and Lap complete on the apron
- [ ] Plunge the moment the ball reaches the shooter lane: the loop gate opens and the Pit
      Stop counts down (the ball counts after 200 ms now)
- [ ] A soft plunge that rolls back after 2.5 to 3 s waits in the lane for another plunge, not
      launched by the kicker (a rollback within 4 s now, v0.3.77)
- [ ] Tires target in the pit, hold both flippers: "Softs on!", and the pit's gauge says
      Softs in purple. Change back: Hards in green
- [x] No "No answer from board(s) []" in the log as a game starts (the list is never empty now)
- [ ] "No answer from board(s) [3]" and "[2]" now and then, mid-game (Dec 22: 20:16 and 20:20,
      and 14 in the log before): a legacy OPP board misses a reply. Board 3 has the left flipper
      button too, but these don't line up with its missed presses (19:53). Check the boards'
      USB and chain cables
- [ ] A game's end: after the match, every score stays up in the backbox for 10 s (the
      winner's blinking), the apron's Death Save animation starts at once, then attract
- [ ] Pure Evil: its target comes up as it starts, and drops as the ball ends
- [ ] The multiplier going up (two good laps, or Backfire Pops): its picture on the apron,
      the inserts climbing with the chimes, "Two X multiplier engaged!"; again to 5X: "Five X
      multiplier! Floor it!". Loud enough? Too much?
- [ ] Locks in a game of one (since v0.3.74): lock GRAND and PRIX, drain. The balls stay in the
      Pot Hole and the Oil Slick, ball 2 plays with one, and the Backfire Hole starts Grand
      Prix with them. Or Grooveline on ball 2 kicks one out to play with. With two players,
      the holes kick theirs out as the ball ends

- [ ] The bridged left lanes are left out (since v0.3.75): maintenance's switch test shows
      `s_inlane1` and `s_outlane1` NOT WIRED, and flips and slingshots ring no bell and score
      nothing from them. The right lanes still score and ring

The backbox (vukery's info lights now, since v0.3.73):

- [ ] Through a two-player game: game over steady between games and out at the start; the
      ball lamp follows the ball, player up follows the turn, players in lights both, shoot
      again with an extra ball, a tilt warning blinks the tilt lamp, and a tilt stays lit
      until the next ball

Also:

- [x] Let Claude reach `grand-prix.local` over SSH (add its key), so `vuk over --logs`
      works from the laptop
- [x] A ball left in a hole is kicked out about a second after power-on
- [ ] **The left flipper button misses presses** (Dec 22, 19:53, in maintenance: one press of
      three reached the board, and for 35 ms; the right one's last 150-250 ms). It's `s_flipper1`,
      0-3-24: clean and gap the cabinet button's leaf switch, and check its wire to board 0-3.
      Then, in SWITCHES, about 20 slow presses each side: every one should show
- [x] vukery-os 0.0.9 (UPDATE, then reboot): power-on to attract in about 45 s, from 90
- [ ] It comes up every time over a few power cycles (wait for attract each time)
- [ ] In the computer's BIOS, a "fast boot" option, if it has one: its own start is 8 s
- [ ] `vuk on` over SSH (vukery 0.3, vukery-os 0.0.11: UPDATE, then reboot): with the game
      running, it restarts just the game, attract back in seconds, with no password. Then
      `vuk off` stops it and `vuk on` starts it again, neither asking for a password
- [ ] Change the `vukery` user's password: it's still the default, and SSH takes it
- [ ] The hardware below (#10, and the Hardware section): `s_trough1`, the left lanes,
      display 4, the service buttons, the loop gate servo, the tach

After UPDATE to `v0.3.71` or later (vukery 0.2.14):

- [ ] vukery's CobraPin code is rebuilt in small parts (the same bytes to the boards, as its
      specs check): it starts as quickly, every coil fires in COILS, the flippers hold, the
      slings and pops fire by themselves, and the lamps and LEDs run attract's shows
- [ ] A whole game, then the log: no new warnings from `cobrapin` ("No answer from board(s)"
      as before is the cables, above)

Later: vukery and vukery-os
--------------------------

- [ ] **The splash from power-on** ("vuk_ brace for vukery..."): the screen is black from the
      firmware's logo until `i915` loads, about 30 s in, and Plymouth draws it. The UKI's own
      splash (systemd-stub's `.splash`) can't be turned to each machine's rotation (Grand Prix's
      is inverted). Either Plymouth in the initrd, on the kernel's built-in firmware framebuffer
      (`efi-framebuffer`, `simple-framebuffer`), or a splash that reads the same either way up
- [ ] vukery's loading screen stays at least 3 s (`WAITING_AT_LEAST`, so it can be read): 1 s
      would take 2 s off every start
- [ ] A game whose packages are broken (a power cut during UPDATE, on vukery-os before 0.0.9)
      loops on a black screen: vukery-os could see `uv run` fail and reinstall them
- [ ] `uv run` stays resident for 42 MB while the game runs: `.venv/bin/vuk us` wouldn't
      (memory's plentiful: 420 MB of 5.3 GB in attract)
- [ ] The initrd's base (32 MB: perl, gconv, udev's hwdb) and microcode (23 MB) are most of the
      76 MB UKI, which the firmware reads in 8.5 s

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
11. ~~Bug: xubuntu booted to the lock screen~~ (gone: the machines run
    vukery-os, which has no desktop or lock screen)
12. ~~Multiplier needs a more in your face callout and/or paird with a slide
    and/or a light show with those lamps.~~ (done: its picture on the apron, its
    inserts climbing with the chimes, a callout for 2X and for 5X. Check on
    the machine that the chimes and the picture feel right)
13. ~~The delay of start working after switching credits to freeplay~~ (none
    now: switched in maintenance's ADJUSTMENTS, start works as maintenance
    closes. Note the time if it's seen again on the machine)

Integration Tests
-----------------

- More full games as the game grows: `tests/test_three_balls.py` plays
  random ones with `tests/robot.py`, keeping count of the three balls, and
  `tests/test_a_whole_game.py` plays scripted ones: every multiball to Red
  Line's checkered flag (the Grand Prix super jackpot on the way), two
  players, Pure Evil driven off on its lap, four players to the match and the
  champs, and credit play running out of credits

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
  (every 3 laps, `modes/racing_gods/`),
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
  the winner's blink go through `modes/shared/score_displays.py`): that a blank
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
  now; `s_service_*` are commented out in `config/switches.yaml`). Tagged
  `service_enter`, `service_up`, `service_down` and `service_esc`, vukery's
  maintenance takes them as they are

Hardware
--------

- `s_trough1` (0-3-26, at the trough's eject end) never changes state:
  0 changes in any session since Nov 20, still after the screw fix,
  while `s_trough2` / `s_trough3` change dozens of times a session.
  It's type NC, so an open circuit reads as "ball here" all the time.
  That throws the trough's ball count off (it was MPF's "Received
  unexpected ball"): an extra ball fed and auto launched, a ball ending
  early, and a wait after a game while ball search looks for a ball it
  thinks is missing. Check its wire, connector / crimp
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
  ball still in the lane (the debounce covers short bounces only). A ball
  is counted there 200 ms after it arrives (`entrance_count_delay`), so a
  quick plunge still counts
- Segment display 4 needs solder work
- The GRAND "A" lamp (`l_grand3`, 0-1-22) probably needs its connector
  checked
- Possible bug, needs more confirmation: a player-up lamp stayed on the
  previous player into the next player's ball (seen 2026-11-22: player
  2's lamp still lit while player 3 was up, until partway through the
  ball), so it looked like the wrong player was up. The game took the
  turns in order, and the lamp is set on `ball_starting`, before the
  ball's fed (`modes/info_lights/`; checked locally). Likely an LED
  update to the second OPP board (the player-up lamps are on its LED
  chain) that was dropped or late. If it happens again, note the time
  and player: `config/environments/production.yaml` logs every board
  message and LED update for now (`cobrapin: is_debugging`, and the
  `cobrapin.*.lights` logging components), so the log will show it
