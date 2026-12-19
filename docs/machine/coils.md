Coils
=====

!!! danger "These boards have no watchdog"
    A coil that's held on stays on if the computer freezes. Turn the coils' power off before working on the machine.

The flippers, slingshots and pop bumpers are fired by the boards themselves, from the rules at the end of the file.
The game fires everything else.

The coils that kick a ball out (the trough, the shooter lane's kicker and the three holes) try
again every couple of seconds until the ball is out. From the 5th kick on they kick a little harder,
the same each time: see `eject_coil_retry_pulse` in `config/playfield.yaml`.

The file
--------

`config/coils.yaml`:

```yaml
--8<-- "config/coils.yaml"
```
