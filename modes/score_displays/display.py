"""One of the backbox's MyPinballs score displays: 7 digits that show 0 to 9 and blanks, and blink.

Several modes can have something on a display at once. Each uses its own layer, and the highest one
shows.
"""

from typing import Any

DIGITS = 7
LAYERS = (                    # lowest first
    "attract",
    "score",
    "evil",
    "roll",                   # a big award, counting up
    "countdown",
    "winner",
    "match",
)


class ScoreDisplay:
    def __init__(self, port: Any, number: int) -> None:
        self.port, self.number = port, number
        self.layers: dict[str, tuple[str, bool]] = {}
        self.blank = f"3:{number}\n".encode()
        self.sent = b""               # what the board was told last

    def start(self) -> None:
        """Blank, whatever the board had on."""
        self._tell(self.blank)

    @property
    def text(self) -> str:
        return self._top()[0]

    @property
    def is_blinking(self) -> bool:
        return self._top()[1]

    def show(self, layer: str, text: str, blinking: bool = False) -> None:
        """Digits and spaces, against the right. No text leaves it blank."""
        self.layers[layer] = (text, blinking)
        self._send()

    def remove(self, layer: str) -> None:
        self.layers.pop(layer, None)
        self._send()

    def clear(self) -> None:
        self.layers.clear()
        self._send()

    def _top(self) -> tuple[str, bool]:
        return next(
            (self.layers[layer] for layer in reversed(LAYERS) if layer in self.layers),
            ("", False),
        )

    def _send(self) -> None:
        """Tell the board, if it's anything new: ``1:`` shows, ``2:`` blinks, ``3:`` blanks.

        Blank digits are spaces: with anything else in front of a number, the board shows 0.
        """
        text, blinking = self._top()
        digits = text.rjust(DIGITS)[-DIGITS:]
        shows = f"{2 if blinking else 1}:{self.number}:{digits}\n".encode()
        command = shows if text.strip() else self.blank
        if command != self.sent:
            self._tell(command)

    def _tell(self, command: bytes) -> None:
        self.port.write(command)
        self.sent = command
