"""Arrivals: a mode's scene comes onto the apron in blocks, over what was there."""

from playing import arrived, pictures, plunged, racing
from vukery.testing import expect

from modes.shared.arrivals import ARRIVES_IN, OVERLAP


def _red_flag(game):
    racing(game)
    game.post("green_flag_under_red")


def describe_arrivals():
    def it_is_ready_before_the_first_game(game):
        expect(game.mode("arrivals")).to_be_running()

    def it_brings_the_pictures_in_before_the_scene(game):
        _red_flag(game)
        expect(game.overlays()).to_contain("arriving")
        expect(pictures(game)).to_contain("red-flag")
        expect(game.scene()).not_to_equal("under_red")

        arrived(game)
        expect(game.scene()).to_equal("under_red")
        game.advance(OVERLAP)
        expect(game.overlays()).not_to_contain("arriving")

    def it_dissolves_the_background_in_under_what_goes_over_it(game):
        _red_flag(game)
        shaders = game.display.shaders_on("apron")
        values = [(shader.picture, dict(shader.values)) for shader in shaders]
        arriving = {picture: given["seconds"] for picture, given in values if "seconds" in given}
        expect(arriving["red-flag"]).to_equal(ARRIVES_IN)
        expect(arriving["overlay-right"]).to_equal(0)               # the corner's there already

    def it_leaves_the_pictures_under_a_dimmed_one_as_bright_as_ever(game):
        plunged(game)                                           # the pit stop arrives, dimmed
        game.advance(3)
        values = [dict(shader.values) for shader in game.display.shaders_on("apron")]
        expect([(given["seconds"], given["brightness"]) for given in values]).to_equal(
            [(0, 1), (0, 1)],                                   # the pit's view and mirror
        )

    def it_takes_them_away_with_a_scene_that_never_came(game):
        racing(game)
        game.switch("s_target_bonus", times=8)      # the extra ball lights, and arrives
        expect(game.overlays()).to_contain("arriving")

        game.switch("s_inlane2")                    # and it's collected on its way
        expect(game.overlays()).not_to_contain("arriving")
        arrived(game)
        expect(game.scene()).to_equal("extra_ball_collected")
