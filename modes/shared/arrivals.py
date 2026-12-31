"""How a scene arrives on the apron: its background, in big blocks, dissolves in over what was there
and sharpens to the apron's blocks (`assets/shaders/pixelate.frag`), under the pictures that go over
it, which are there from the start; then the scene takes over, words and all. The `arrivals` mode
draws them."""

from .theme import DIMMED

ARRIVES_IN = 0.5              # seconds
OVERLAP = 0.1                 # seconds the pictures stay over the scene, so nothing flickers
LAYERS = 3                    # pictures at most: a background, a view and a frame
UNDER_THE_SHADE = 1 - int(DIMMED[6:], 16) / 255     # how bright a picture is under DIMMED


def arrive(mode, scene, pictures, *, is_dimmed=False, **show):
    """`scene`, shown as `show_scene` would, once its `pictures` (whole-display ones, the first
    under the rest) have arrived over what's on the display: `is_dimmed`, as dark as they are
    under the scene's shade."""
    brightness = UNDER_THE_SHADE if is_dimmed else 1.0
    mode.post("arrival", pictures=pictures, brightness=brightness, scene=_arriving(scene))
    mode.delay(_arriving(scene), ARRIVES_IN, lambda: mode.show_scene(scene, **show))


def leave(mode, scene):
    """`scene` goes, or doesn't come, if it's still arriving."""
    mode.cancel_delay(_arriving(scene))
    mode.post("arrival_cancelled", scene=_arriving(scene))
    mode.remove_scene(scene)


def _arriving(scene):
    return f"arriving_{scene.__name__}"
