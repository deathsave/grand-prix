Switches
========

The left lanes
--------------

The left inlane and outlane switches (`s_inlane1`, `s_outlane1`) are bridged: on the machine they fire together, with
no ball, after a coil fires. So `config/environments/production.yaml` makes them `is_wired: false`: the machine
never hears of them, so a flip alone sets off no Tune Up, no outlane save, no points and no bell
(maintenance shows them `NOT WIRED`). In development and in specs they work. Once they're fixed,
take those lines out.

The file
--------

`config/switches.yaml`:

```yaml
--8<-- "config/switches.yaml"
```
