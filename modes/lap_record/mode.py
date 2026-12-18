"""The Lap Record: each player's fastest lap, for the high scores (`best_lap`, lowest wins), and a
scene the moment a lap beats the record.

The record to beat is the high score table's as the game starts, then each lap that beats it, by
anyone in the game. With nobody on the table yet, there's no record to beat: the game's fastest lap
just goes on it at the end.
"""

from vukery import Mode, on

from .scenes import lap_record

CATEGORY = "best_lap"
SHOWN_FOR = 3                 # seconds


class LapRecord(Mode):
    priority = 2500           # over the race and its good lap, under the tips
    start_on = "game_started"
    stop_on_ball_end = False
    scenes = (lap_record,)

    player_vars = {
        "best_lap": 0,        # milliseconds; 0 is none yet
    }

    def mode_start(self):
        table = self.high_score().tables[CATEGORY]
        self.to_beat = table[0] if table else None      # (who, milliseconds)

    def high_score(self):
        return self.machine.modes["high_score"]

    @on.event("lap_complete")
    def timed(self, seconds=0.0):
        lap = round(seconds * 1000)
        if self.player.best_lap == 0 or lap < self.player.best_lap:
            self.player.best_lap = lap

        if self.to_beat is not None and lap < self.to_beat[1]:
            self.beat(lap)

    def beat(self, lap):
        who, record = self.to_beat
        read = self.high_score().formatted

        self.publish(time=read(CATEGORY, lap), was=f"{who} {read(CATEGORY, record)}")
        self.show_scene(lap_record, seconds=SHOWN_FOR)
        self.play_sound("fly_by")
        self.post("lap_record_broken", milliseconds=lap)
        self.to_beat = (self.player.name, lap)
