The machine
===========

A 1976 Williams Grand Prix, with its relays replaced by five driver boards and a small computer.

![Playfield Wiring](https://github.com/deathsave/grand-prix/raw/main/misc/images/wiring/playfield-backside.png)

Left is 1, right is 2
---------------------

Pairs are numbered from the player's side, always: `s_flipper1` is the left flipper, and `s_outlane2` is the right
outlane.

The boards
----------

The conversion started in 2018 on OPP's Cypress boards. A CobraPin satellite joined them later, when the Cypress
parts became hard to find.

| Number | Board | What's on it |
|---|---|---|
| `0-0` | OPP Cypress, in the cabinet | the chimes, the shaker and the backbox lamps |
| `0-1` | OPP Cypress, back of the playfield | the drop target, the Pot Hole, Grooveline and Start |
| `0-2` | OPP Cypress, middle of the playfield | the left flipper, the right slingshot, the lanes and the kicker |
| `0-3` | OPP Cypress, near the Pot Hole | the right flipper, the left slingshot and the trough |
| `1-0` | CobraPin satellite | the pops, the holes' coils, the spinner, the pit targets, the LEDs and the loop gate |

A number is the chain, the board, then the pin. `config/environments/production.yaml` says which chain is which, and
vukery finds their ports.

- [Switches](switches.md)
- [Lights](lights.md)
- [Coils](coils.md)

`config/dashboard.yaml` has where each light and switch sits. Drag one in `uv run vuk me` to move it.

The parts
---------

- [Mini 5" HDMI display](https://www.amazon.com/dp/B0CP3DH3LN), on the apron
- [MLLSE M2 mini PC](https://www.newegg.com/mllse-m2/p/2SW-00A4-00007)
- [OPP Cypress boards](https://pinballmakers.com/wiki/index.php?title=OPP-Cypress)
- [CobraPin satellite board](https://pinside.com/pinball/shops/shop/1254-cobra-amusements/05354-cobrapin-satellite-board)
- [MyPinballs segment displays](https://missionpinball.org/latest/hardware/mypinballs/wiring/): [what's on them](../media/displays.md#the-score-displays)
- [Shaker motor, lol](https://www.amazon.com/dp/B0BNT5SHBS)

Flashing a Cypress board and loading its wing settings is in
[misc/opp_board_config](https://github.com/deathsave/grand-prix/tree/main/misc/opp_board_config).
