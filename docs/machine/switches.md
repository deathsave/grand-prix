Switches
========

The left lanes
--------------

The left inlane and outlane switches (`s_inlane1`, `s_outlane1`) are bridged: on the machine they fire together, with
no ball, after a coil fires. So `is_left_lanes_working` is 0 in `config/environments/production.yaml`, which turns
off Tune Up and the left side of the outlane save. Once they're fixed, take that setting out.

The file
--------

`config/switches.yaml`:

```yaml
--8<-- "config/switches.yaml"
```
