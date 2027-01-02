"""Takes the docs' pictures of the display (docs/images/screens): plays the game to each moment in
the simulator, and saves what the machine's display draws there. Run it after changing a screen:

    uv run python scripts/screenshots.py            # all of them
    uv run python scripts/screenshots.py pit bonus        # some
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import pyglet

GAME = Path(__file__).parents[1]
sys.path[:0] = [str(GAME / "tests")]

from playing import in_the_pit, lap, racing
from vukery.mc.app import Brushes, FontBook, ImageBook, draw
from vukery.testing import GameRig

OUT = GAME / "docs" / "images" / "screens"
DISPLAY, WIDTH, HEIGHT = "apron", 640, 384          # the docs show them this wide
MOMENTS = {}


def moment(function):
    """A picture, named for its function."""
    MOMENTS[function.__name__.strip("_").replace("_", "-")] = function
    return function



def play(game, score=0, laps=0):
    """Under green, with a score and laps that look like a real game."""
    racing(game)
    game.player.lap_count = laps
    game.player.score = score


def multiball(game, name, jackpot=None):
    play(game, score=384_250, laps=12)
    game.post(f"{name}_qualifier_hit")
    game.advance(2)
    if jackpot:
        getattr(game.machine.modes[name], f"show_{jackpot}")()
        game.advance(0.5)


def hold_flippers(game, seconds=4.5):
    game.switch("s_flipper2", state="active")       # the right flipper
    game.advance(seconds)


# --- the moments


@moment
def attract(game):
    game.advance(14)                  # Death Save's animation is first


@moment
def tip(game):
    game.advance(13)
    for _ in range(2):
        game.switch("s_flipper2")
        game.advance(1)
    game.advance(7.2)                 # the words type themselves


def on_credit_play(game):
    game.machine.settings.set("free_play", 0)
    game.advance(13)


@moment
def credits_added(game):
    on_credit_play(game)
    game.switch("s_credit", times=3)
    game.advance(0.5)


@moment
def credits_needed(game):
    on_credit_play(game)
    game.switch("s_start")
    game.advance(0.5)


@moment
def pit(game):
    in_the_pit(game)
    game.player.score = 1_240


@moment
def countdown(game):
    in_the_pit(game)
    game.player.evil_number = 999999
    game.switch("s_pit_fuel")
    game.advance(0.6)


@moment
def off_the_line(game):
    play(game, score=52_400, laps=3)
    game.machine.modes["skill_shots"].made_off_the_line()
    game.advance(0.5)


@moment
def green_flag(game):
    play(game, score=87_650, laps=6)
    game.advance(1)


@moment
def backfire(game):
    play(game, score=96_300, laps=6)
    game.post("pit_required_lube")
    game.post("backfire_qualified")
    game.advance(6)
    for _ in range(4):
        game.switch("s_pop1")


@moment
def red_flag(game):
    play(game, score=104_200, laps=9)
    game.post("red_flag")
    game.advance(1)


@moment
def pure_evil(game):
    play(game, score=215_900, laps=9)
    game.post("pure_evil_enters")
    game.advance(3)


@moment
def extra_ball_lit(game):
    play(game, score=143_700, laps=8)
    game.player.prix_chain = 4
    for _ in range(4):
        game.switch("s_target_bonus")
    game.advance(1)


@moment
def extra_ball(game):
    extra_ball_lit(game)
    game.switch("s_inlane2")
    game.advance(0.6)


@moment
def grooveline(game):
    multiball(game, "grooveline")


@moment
def grooveline_jackpot(game):
    multiball(game, "grooveline", jackpot="jackpot")


@moment
def luxury(game):
    multiball(game, "luxury")


@moment
def luxury_jackpot(game):
    multiball(game, "luxury", jackpot="jackpot")


@moment
def grand_prix(game):
    multiball(game, "grand_prix")


@moment
def grand_prix_jackpot(game):
    multiball(game, "grand_prix", jackpot="jackpot")


@moment
def leader_bonus(game):
    multiball(game, "grand_prix")
    game.player.score = 120_000       # under the replay score
    for _ in range(3):
        lap(game)


@moment
def super_jackpot(game):
    multiball(game, "grand_prix", jackpot="super_jackpot")


@moment
def red_line(game):
    multiball(game, "red_line")


@moment
def red_line_shift(game):
    multiball(game, "red_line")
    for _ in range(10):
        game.switch("s_spinner")


@moment
def checkered_flag(game):
    multiball(game, "red_line", jackpot="super_jackpot")


@moment
def hold_for_tip(game):
    multiball(game, "grooveline")
    hold_flippers(game)


@moment
def replay(game):
    play(game, score=488_000, laps=14)
    game.player.score = 512_300


@moment
def bonus(game):
    play(game, score=263_400, laps=11)
    game.player.luxury_chain = 6
    game.player.is_grooveline_played = 1
    game.drain(saves=False)
    game.advance(12)            # the total is up; the next ball comes at 15, after the 2 s for words


@moment
def tilt(game):
    play(game, score=74_150, laps=4)
    for _ in range(3):
        game.switch("s_tilt")
        game.advance(1)



# --- taking them


class Camera:
    def __init__(self):
        self.window = pyglet.window.Window(WIDTH, HEIGHT, visible=False)
        self.fonts, self.images = FontBook(), ImageBook()
        self.raw = Path(tempfile.mkdtemp()) / "screen.png"

    def take(self, game, path):
        for _ in range(2):            # the first draw loads the pictures
            pyglet.clock.tick()
            self.window.dispatch_events()
            draw(self.window, game.display, DISPLAY, Brushes(self.fonts, self.images))
            drawn = pyglet.image.get_buffer_manager().get_color_buffer()
            drawn.save(str(self.raw))
            self.window.flip()
        shrink(self.raw, path)


def wait_for_the_words(game):
    """Blinking words fade in and out: go on to when they're all the way in."""
    def seen():
        return sum(text.opacity for text in game.display.texts(DISPLAY))

    brightest = 0
    for _ in range(50):               # a second: any blink in full
        brightest = max(brightest, seen())
        game.advance(0.02)
    for _ in range(50):
        if seen() >= brightest * 0.98:
            return
        game.advance(0.02)


def shrink(raw, path):
    """A Mac's screen draws it at twice the size, and a PNG is over a megabyte."""
    scale = f"scale={WIDTH}:{HEIGHT}:flags=lanczos"
    command = ["ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", scale, "-q:v", "3", path]
    subprocess.run(command, check=True)


def main(names):
    if unknown := set(names) - set(MOMENTS):
        sys.exit(f"No picture named {', '.join(sorted(unknown))}. There are: {', '.join(MOMENTS)}")

    OUT.mkdir(parents=True, exist_ok=True)
    camera = Camera()
    for name in names or MOMENTS:
        game = GameRig(GAME)
        try:
            MOMENTS[name](game)
            wait_for_the_words(game)
            camera.take(game, OUT / f"{name}.jpg")
        finally:
            game.stop()
        print(name)


if __name__ == "__main__":
    main(sys.argv[1:])
