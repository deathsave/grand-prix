Running the machine
===================

The machine is a mini PC with Ubuntu or Xubuntu, the five boards on USB and the apron's display on HDMI. vukery's
docs cover [running a machine](https://vukery.com/running/) and
[CobraPin hardware](https://vukery.com/hardware/cobrapin/) in general. This is what's particular to this one.

Setting it up
-------------

1. **Turn the coils' power off.**
1. Install `ffmpeg` and [uv](https://docs.astral.sh/uv/):

    ```console
    sudo apt install git curl ffmpeg
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

1. In a new terminal, get the game:

    ```console
    git clone https://github.com/deathsave/grand-prix.git
    cd grand-prix
    uv sync
    ```

1. Start it. The log should list five boards:

    ```console
    DISPLAY=:0 VUK_ENV=production uv run vuk us
    ```

1. Try every switch and light in the [maintenance mode](https://vukery.com/modes/built-in/maintenance/).
1. Turn the coils' power on, and try each coil there.
1. Play a game. End a ball with a flipper button held: the flipper has to drop.
1. Start the game whenever the machine does:

    ```console
    uv run vuk on
    ```

Coming from the MPF version on the same computer? It has to be stopped first. See
[MIGRATION.md](https://github.com/deathsave/grand-prix/blob/main/MIGRATION.md#to-run-on-the-machine), which also says
how to go back.

Settings for the real machine
-----------------------------

`config/environments/production.yaml` is merged over the rest when `VUK_ENV=production`: the boards, and the
[left lanes' switches](../machine/switches.md#the-left-lanes) being off.

The game starts on free play. [Credits](../modes/credits.md#free-play-or-credits) says how to change it.
