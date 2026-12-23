"""The apron between games: Death Save's animation, then the high scores and the Pit Crew's tips,
over and over, from the moment a game ends.

The right flipper goes on to the next one, and the left flipper back: each slides in from its
flipper's side. A tip's words come up one at a time, as if someone were typing them.
"""

import re

from vukery import Mode, on

from ..shared.tips import TIPS
from .scenes import death_save, evil_tip, splash, tip

DEATH_SAVE_FOR = 12           # the animation's 10 seconds, and a look at the last of it
SPLASH_FOR = 15
TIP_FOR = 10
WORD_EVERY = 0.15             # the longest tip takes about 7.5 s
LINE_AFTER = 0.3
CURSOR = "_"
TEXTS = ("title", "line1", "line2", "line3", "line4")


class Tips(Mode):
    priority = 110
    # as a game ends too, not after its final scores: the scores are on the backbox
    start_on = ("mode_attract_started", "mode_final_scores_started")
    stop_on = ("game_start", "service_mode_entered")        # attract's, and the final scores
    is_game = False         # it runs between games
    scenes = (death_save, splash, tip, evil_tip)

    def mode_start(self):
        self.page = 0         # 0 is the splash, then a page for each tip
        self.show_scene(death_save)
        self.delay("page", DEATH_SAVE_FOR, self.show_page)

    @on.event("sw_right_flipper")
    def next_page(self):
        self.turn(1)

    @on.event("sw_left_flipper")
    def last_page(self):
        self.turn(-1)

    def turn(self, pages):
        self.page = (self.page + pages) % (1 + len(TIPS))
        self.play_sound("whoosh")
        self.show_page(enters="right" if pages > 0 else "left")

    def show_page(self, enters=None):
        self.cancel_delay("word")
        if self.page == 0:
            self.publish(
                laps_champ=self.champ("lap_count", "Laps"),
                shift_champ=self.champ("shift_count", "Shifts"),
                lap_record=self.record("best_lap"),
            )
            self.only(splash, enters)
        else:
            self.show_tip(TIPS[self.page - 1], enters)

        seconds = TIP_FOR if self.page else SPLASH_FOR
        self.delay("page", seconds, self.next_page)

    def champ(self, category, unit):
        entries = self.machine.modes["high_score"].entries(category)
        if not entries:
            return "Nobody yet"

        best = entries[0]
        return f"{best.name}: {best.value} {unit}"

    def record(self, category):
        high_score = self.machine.modes["high_score"]
        entries = high_score.entries(category)
        if not entries:
            return "Nobody yet"

        best = entries[0]
        return f"{best.name}: {high_score.formatted(category, best.value)}"

    def show_tip(self, shown, enters):
        # shown first, so the tip that's leaving keeps its own words
        self.only(evil_tip if shown.is_evil else tip, enters)
        texts = dict.fromkeys(TEXTS, "")
        self.publish(picture=shown.picture, color=shown.color, **texts)

        words = [text.format(**self.replay()) for text in (shown.title, *shown.lines)]
        self.to_type = list(zip(TEXTS, words, strict=False))
        self.type_word(1)

    def only(self, scene, enters):
        self.show_scene(scene, enters=enters)
        for other in self.scenes:
            if other is not scene:
                self.remove_scene(other)

    def type_word(self, count):
        """Show the first ``count`` words of the line being typed, then go on to the next word."""
        name, text = self.to_type[0]
        words = re.findall(r"\s*\S+", text)           # with the spaces before them: indents stay
        line_done = count >= len(words)
        self.publish(**{name: "".join(words[:count]) + ("" if line_done else CURSOR)})

        if not line_done:
            self.delay("word", WORD_EVERY, lambda: self.type_word(count + 1))
            return
        self.to_type.pop(0)
        if self.to_type:
            self.delay("word", LINE_AFTER, lambda: self.type_word(1))

    def replay(self):
        """What the Replay tip says: the score to beat now, and what it's worth."""
        free_play = self.machine.settings.get("free_play")
        return {
            "replay_score": f"{self.machine.modes['replay'].current_score:,}",
            "replay_award": "an extra ball" if free_play else "a free game",
        }
