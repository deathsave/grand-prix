"""The extra ball, lit."""

from vukery.shows import HOLD, flash, lit, show, step


@show
def extra_ball_lit():
    """The outlane's insert, and PRIX flashing, until it's collected."""
    yield step(HOLD, shows=[lit("l_outlane_top2"), flash("tag_lights_prix")])
