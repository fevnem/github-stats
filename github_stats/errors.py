"""Failure output.

A README embed must never show a broken-image icon, so an error is drawn as a
card of the right size and returned with HTTP 200. Something always renders.
"""

from __future__ import annotations

import html

from github_stats import cards
from github_stats.config import MONO

SIZES = {"streak": (520, 200), "activity": (880, 250), "field": (900, 400)}


def error_card(kind: str, palette: dict, message: str) -> str:
    """A drawable card carrying the reason, in the size the caller expected."""
    width, height = SIZES.get(kind, (520, 200))
    reason = html.escape(message[:70])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"'
        f' width="{width}" height="{height}" role="img" aria-labelledby="et ed">\n'
        f'<title id="et">Stats unavailable</title>\n'
        f'<desc id="ed">{reason}</desc>\n'
        + cards.chrome_open(palette, width, height) + '\n'
        + cards.header(palette, "STATS UNAVAILABLE", width) + '\n'
        + f'<text x="{width / 2:.0f}" y="{height / 2 + 2:.0f}" text-anchor="middle"'
          f' font-family="{MONO}" font-size="13" letter-spacing="1.5"'
          f' fill="{palette["ink"]}">{reason}</text>\n'
        + cards.chrome_close(palette, width, height) + '\n</svg>\n')
