"""Grand Prix's colors (MPF's named_colors.yaml), and its pixel font."""

from vukery.media.scenes import Text

CYAN = "00e9ff"       # full lube; Grooveline
AQUA = "01fff2"       # full fuel
LIME = "57f135"       # full tires, good things; Green Flag
PINK = "df02e3"       # low fuel; Grand Prix
PURPLE = "6a0ec3"     # Luxury
MAGENTA = "c661ed"    # low tires
ORANGE = "ff7f35"     # low lube; Backfire
RED = "ff003b"        # empty, bad things; Red Line
HARDS = "50f02c"      # the two kinds of tires (`tire_change`)
SOFTS = "ca63f1"
YELLOW = "ffe600"
GOLD = "ffb000"         # an award
WHITE = "ffffff"
LIGHT_RED = "ff6b6b"  # Pure Evil's tip
DIMMED = "000000cc"     # over a picture, so words stand out

READABLE = "jersey10"   # in blocks, as the apron is: all but the biggest titles, in still-time
TALLER = 1.4            # its letters are smaller for their size than the titles'
OUTLINE = 4             # pixels of black around words over a busy picture
SHADOW = 2              # display pixels down and right: just enough to lift words off a picture


def pixel_text(text, size=0.1, **place):
    """A line in READABLE, as tall at its `size` as a title is at its own."""
    return Text(text, size=size * TALLER, font=READABLE, shadow_offset=SHADOW, **place)


def title_text(text, size=0.1, **place):
    """A title, in the apron's own font, over its shadow."""
    return Text(text, size=size, shadow_offset=SHADOW, **place)
