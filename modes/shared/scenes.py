"""What the modes' scenes are made of, on the apron."""

from vukery.media.scenes import Image, Scene, Shader

from .arrivals import ARRIVES_IN
from .drifts import JACKPOT, SUPER_JACKPOT
from .multiballs import JACKPOT_FOR, SUPER_JACKPOT_FOR
from .pixels import PIXEL, pixelated
from .resources import LOW_FLASH
from .theme import CYAN, PINK, WHITE, pixel_text

REAR_VIEW = "rear-view"       # the mirror's frame
LOGO = "grand-prix-logo"      # sharp over the pictures, which are in blocks
CORNER = "overlay-right"      # where a special mode's name goes
BLANK_DIAL = "gauge-blank"    # under a gauge, so a low one flashes on its face


def drivers_seat(background, mirror):
    """The view from the driver's seat: the gauges, the laps and the ball (MPF: pit_slide). The
    background and mirror are actors, still or moving."""
    driver = pixel_text("{player.name}", x=0.545, y=0.105, size=0.06, color=CYAN)
    # in the same font as the tires' compound
    laps = pixel_text(
        "Laps: {player.lap_count}",
        x=0.61,
        y=0.16,
        size=0.057,
        color=PINK,
        anchor="left",
    )
    ball = pixel_text(
        "Ball: {player.ball}",
        x=0.61,
        y=0.088,
        size=0.057,
        color=WHITE,
        anchor="left",
    )

    # The gauges: a picture for each level, 0 (empty) to 2 (full), flashing while it's low
    lube = gauge("lube", x=0.09, y=0.86, width=0.2625)
    tires = gauge("tires", x=0.3, y=0.57, width=0.3)
    # hards or softs (`tire_change`), as the pit says: it runs as long as the ball's in play
    compound = pixel_text(
        "{pit_gauges.tires}",
        x=0.3,
        y=0.425,
        size=0.0375,
        color="{pit_gauges.tires_color}",
    )
    fuel = gauge("fuel", x=0.12, y=0.14, width=0.35)

    return Scene(
        background,
        mirror,
        Image(REAR_VIEW),
        Image(LOGO, x=0.081, y=0.531, width=0.147),       # on the frame's panel, where it was
        *lube,
        *tires,
        compound,
        *fuel,
        laps,
        ball,
        driver,
    )


def gauge(resource, **place):
    """A resource's gauge (`pit_gauges`), over a blank dial, so a low one flashes on its face."""
    steady = Image(f"{{pit_gauges.{resource}_steady}}", **place)
    low = Image(f"{{pit_gauges.{resource}_low}}", **place).blinks(every=LOW_FLASH)
    return Image(BLANK_DIAL, **place), steady, low


def seat_pictures(background, mirror):
    """What the driver's seat arrives with (`arrive`): the view and the mirror, before the
    gauges."""
    return (background, mirror, REAR_VIEW)


def the_car():
    """The splash: the car, in blocks, with the game's name sharp over it, where it always was."""
    logo = Image(LOGO, x=0.744, y=0.765, width=0.317)
    return Scene(pixelated("splash"), logo).placed()


def mode_slide(image, name):
    """A special mode: its picture, with its name pulsing in the corner."""
    title = pixel_text(name, x=0.7, y=0.09, size=0.108, color=WHITE)
    return Scene(pixelated(image), Image(CORNER), title.blinks(every=0.25, will_fade=True))


def slide_pictures(image):
    """What a special mode arrives with (`arrive`): its picture, before its name."""
    return (image, CORNER)


# --- the jackpots, over a multiball's scene: the same for every one, its words in its picture


def a_jackpot(mode):
    return Scene(_drifting(JACKPOT, mode, JACKPOT_FOR))


def a_super_jackpot(mode):
    return Scene(_drifting(SUPER_JACKPOT, mode, SUPER_JACKPOT_FOR))


def _drifting(drift, mode, lasts):
    """Arriving in blocks, and turning and zooming as `mode` picked (`GrandPrixMultiball`)."""
    values = {
        "seconds": ARRIVES_IN,
        "resting": PIXEL,
        "lasts": lasts,
        "toward": drift.toward,
        "turn": f"{{{mode}.turn}}",
        "zoom_by": f"{{{mode}.zoom_by}}",
    }
    return Shader("drift", picture=drift.picture, values=values)
