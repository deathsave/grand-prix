Running the machine
===================

The machine is a mini PC running [vukery-os](https://vukery.com/running/vukery-os/), the five boards on USB and the
apron's display on HDMI. It boots straight into the game. vukery's docs cover
[vukery-os](https://vukery.com/running/vukery-os/), [running a machine](https://vukery.com/running/) and
[CobraPin hardware](https://vukery.com/hardware/cobrapin/) in general. This is what's particular to this one.

Setting it up
-------------

1. **Turn the coils' power off.**
1. Install vukery-os from its USB stick, as [its page](https://vukery.com/running/vukery-os/#installing-a-machine) says,
   with this game (`git@github.com:deathsave/grand-prix.git`) and the name `grand-prix`. The screen is mounted upside
   down.
1. Try every switch and light in the [maintenance mode](https://vukery.com/modes/built-in/maintenance/): hold both
   flippers and start for 2 seconds.
1. Turn the coils' power on, and try each coil there.
1. Play a game. End a ball with a flipper button held: the flipper has to drop.

Updating it
-----------

UPDATE in the maintenance menu takes the game's newest release tag (`vX.Y.Z`), then restarts into it: a change
reaches the machine once it's tagged and pushed. The machine is `grand-prix.local` on the network (`ssh
vukery@grand-prix.local`), and `vuk over --logs` plays its last game again here, with its log.

Settings for the real machine
-----------------------------

`config/environments/production.yaml` is merged over the rest when `VUK_ENV=production`: the boards, and the
[left lanes' switches](../machine/switches.md#the-left-lanes) being off.

The game starts on free play. [Credits](../modes/credits.md#free-play-or-credits) says how to change it.
