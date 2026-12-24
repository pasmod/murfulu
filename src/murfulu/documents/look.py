"""What the Word files we prepare look like, in one place.

The importer leaves out what is only the look — a heading's own colour, a
heading's bold — because the screen and the exporter draw it anyway, and a
heading typed later would lack it. For that both must mean the same values.
The screen has them as tokens (``web/src/styles/tokens.css``, ``--doc-…``).
"""

from __future__ import annotations

#: Headings, the head row of a table and the label of an answer box.
DARK = "#123b5d"
#: Behind a table's head row, and behind an answer box.
HEAD_SHADE = "#e6eff5"
BOX_SHADE = "#f1f6fa"
#: The lines of a table, and the stronger ones around an answer box.
LINE = "#b8c6d1"
BOX_LINE = "#7fa0b8"

#: Word's named highlighter colours, as the values it draws.
HIGHLIGHTS = {
    "yellow": "#ffff00",
    "green": "#00ff00",
    "cyan": "#00ffff",
    "magenta": "#ff00ff",
    "blue": "#0000ff",
    "red": "#ff0000",
    "darkBlue": "#000080",
    "darkCyan": "#008080",
    "darkGreen": "#008000",
    "darkMagenta": "#800080",
    "darkRed": "#800000",
    "darkYellow": "#808000",
    "darkGray": "#808080",
    "lightGray": "#c0c0c0",
    "black": "#000000",
}
