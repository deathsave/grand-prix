Lights
======

The inserts that show how the player's doing are lit by `modes/progress_lights/mode.py`, and the backbox's
ball, players, tilt and game over lamps by vukery's info lights (`info_lights:` at the end of the file;
`modes/info_lights/mode.py` keeps game over steady and blinks a tilt warning). Modes play their own [shows](../media/shows.md) over them.

| Lights | What they show |
|---|---|
| `l_grooveline01` to `10` | laps toward Grooveline |
| `l_bonus01` to `10` | Luxury steps. A spinner hit runs up the ones lit, then flashes them (`luxury_sweep`, once a shot), since the bonus counts out only the ball's |
| `l_grand1` to `5`, `l_prix1` to `4` | the locks for Grand Prix |
| `l_multiplier1`, `2`, `3` | 1X, 2X and 5X |
| `l_signal1` to `4` | Grooveline, Lap of Luxury, Grand Prix and Red Line played. In Red Line, the gear |
| `l_outlane_bottom1` | the heart: the outlane save is lit |
| `l_multiball` | a multiball is ready |
| `l_pit_fuel`, `l_pit_lube`, `l_pit_tires` | flashing: low |
| `l_backbox_match10` to `00` | the match number. In Red Line, the tach |

The file
--------

`config/lights.yaml`, with the light groups at the end:

```yaml
--8<-- "config/lights.yaml"
```
