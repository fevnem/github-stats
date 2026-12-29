"""Activity card designs.

Six different renderings of the same year of contribution data, all sharing one
canvas size (880×250) and one chrome so they are drop-in interchangeable in a
README:

    board    total, streaks and the weekly bars — the dashboard, and the default
    aurora   gradient area + line, the line draws itself
    bars     one column per week, rising from the baseline
    blocks   the year as a 53×7 grid of tiles, revealed by column
    dial     monthly spokes around a dial, with the headline numbers beside it
    spark    nothing but the shape — the trend, no chrome

Each takes the resolved palette, so any design works in any palette and both
themes. Each animation is one-shot and settles: an embed is read, not watched.
"""

from __future__ import annotations

import html
import math

from github_stats import cards
from github_stats.config import MONO, SANS, MONTHS

WIDTH, HEIGHT = 880, 250
DEFAULT_STYLE = "board"

# label, one-line description — surfaced in the web UI
STYLE_INFO = {
    "board": ("Board", "total, streaks and weekly bars — the dashboard"),
    "aurora": ("Aurora", "gradient area and line; the line draws itself"),
    "bars": ("Bars", "one column per week, rising from the baseline"),
    "blocks": ("Blocks", "the year as a 53×7 tile grid, revealed by column"),
    "dial": ("Dial", "monthly spokes around a dial, headline numbers beside it"),
    "spark": ("Spark", "just the shape — no grid, no axes"),
}
STYLE_NAMES = tuple(STYLE_INFO)


def is_style(name: str) -> bool:
    return name in STYLE_INFO


# ---------------------------------------------------------------------------
# shared geometry and chrome
# ---------------------------------------------------------------------------

LEFT, RIGHT, TOP, BOTTOM = 58, 28, 72, 56
INNER_W, INNER_H = WIDTH - LEFT - RIGHT, HEIGHT - TOP - BOTTOM


def _series(weeks: list[tuple[str, int]]) -> list[int]:
    return [total for _, total in weeks]


def _axis(totals: list[int]) -> tuple[int, int]:
    """(peak, axis max) — the top is rounded up to the next ten, and never zero."""
    peak = max(totals) if totals else 0
    top = max(10, -(-int(peak * 1.12) // 10) * 10) if peak else 10
    return peak, top


def _month_marks(weeks: list[tuple[str, int]]) -> list[tuple[int, str]]:
    marks: list[tuple[int, str]] = []
    seen: set[str] = set()
    for index, (date, _) in enumerate(weeks):
        month = date[:7]
        if month not in seen:
            seen.add(month)
            marks.append((index, month))
    if len(marks) > 1 and marks[0][1][5:] == marks[-1][1][5:]:
        marks.pop()                                   # trailing partial month
    # A year window usually starts a few days before January: that leading
    # sliver would put two labels a handful of pixels apart ("DeJan").
    if len(marks) > 1 and marks[1][0] - marks[0][0] < 3:
        marks.pop(0)
    return marks


def _monthly(weeks: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Weekly totals folded into months, oldest first."""
    buckets: dict[str, int] = {}
    for date, total in weeks:
        buckets[date[:7]] = buckets.get(date[:7], 0) + total
    items = list(buckets.items())
    if len(items) > 12:
        items = items[1:]                             # drop a partial leading month
    return items[-12:]


def _polyline_length(points: list[tuple[float, float]]) -> float:
    return sum(math.dist(points[i], points[i + 1]) for i in range(len(points) - 1))


def _plot(totals: list[int]):
    """Points inside the plot box plus the axis maths both charts need."""
    peak, axis_max = _axis(totals)
    scale = INNER_H / axis_max
    step = INNER_W / max(1, len(totals) - 1)
    points = [(LEFT + index * step, TOP + INNER_H - value * scale)
              for index, value in enumerate(totals)]
    return peak, axis_max, scale, step, points


def _grid(p: dict, axis_max: int) -> str:
    lines = "".join(
        f'<line x1="{LEFT}" y1="{TOP + INNER_H * i / 4:.0f}"'
        f' x2="{LEFT + INNER_W}" y2="{TOP + INNER_H * i / 4:.0f}"'
        f' stroke="{p["grid"]}" stroke-width="1"/>' for i in range(5))
    return lines + (
        f'<text x="{LEFT - 12}" y="{TOP + 4}" text-anchor="end" font-family="{MONO}"'
        f' font-size="10" fill="{p["dim"]}">{axis_max}</text>'
        f'<text x="{LEFT - 12}" y="{TOP + INNER_H + 4}" text-anchor="end"'
        f' font-family="{MONO}" font-size="10" fill="{p["dim"]}">0</text>')


def _defs(p: dict, extra: str = "") -> str:
    """Chart gradients, merged into the card's own <defs> by _svg()."""
    return (
        f'<linearGradient id="line" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{p["a3"]}"/><stop offset=".5" stop-color="{p["a2"]}"/>'
        f'<stop offset="1" stop-color="{p["a1"]}"/></linearGradient>'
        f'<linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{p["a2"]}" stop-opacity=".42"/>'
        f'<stop offset="1" stop-color="{p["a1"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="bar" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0" stop-color="{p["a2"]}" stop-opacity=".85"/>'
        f'<stop offset="1" stop-color="{p["a1"]}"/></linearGradient>'
        f'{extra}')


def _svg(p: dict, user: str, title: str, body: str, desc: str,
         extra_defs: str = "") -> str:
    """One card: chrome, content, footer — identical around every design."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}"'
        f' width="{WIDTH}" height="{HEIGHT}" role="img" aria-labelledby="at ad">'
        f'<title id="at">Contribution activity</title>'
        f'<desc id="ad">{html.escape(desc)}</desc>'
        + cards.chrome_open(p, WIDTH, HEIGHT, _defs(p, extra_defs))
        + cards.header(p, title, WIDTH)
        + body
        + cards.footer(p, user, HEIGHT)
        + cards.chrome_close(p, WIDTH, HEIGHT)
        + '</svg>\n')


def _wipe(x: float, y: float, width: float, height: float, dur: float) -> str:
    """A clipPath that wipes its group left-to-right; the base width is settled."""
    return (f'<clipPath id="wipe"><rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}"'
            f' height="{height:.1f}"><animate attributeName="width" from="0"'
            f' to="{width:.1f}" dur="{dur}s" fill="freeze"/></rect></clipPath>')


def _month_row(p: dict, weeks: list, step: float, y: float, x0: float = LEFT) -> str:
    return "".join(
        f'<text x="{x0 + index * step:.0f}" y="{y:.0f}" font-family="{MONO}"'
        f' font-size="10" fill="{p["dim"]}" letter-spacing="1">'
        f'{MONTHS[int(month[5:7]) - 1]}</text>' for index, month in _month_marks(weeks))


# ---------------------------------------------------------------------------
# board — the dashboard: total, streaks, weekly bars
# ---------------------------------------------------------------------------

BOARD_X0, BOARD_X1 = 372.0, 846.0


def board(p: dict, user: str, weeks: list, days: list, motion: bool,
          summary: tuple[int, int, int] | None = None) -> str:
    totals = _series(weeks)
    peak = max(totals) if totals else 0
    total, current, longest = summary if summary else (sum(totals), 0, 0)

    base, top = 188.0, 64.0
    height = base - top
    step = (BOARD_X1 - BOARD_X0) / max(1, len(totals) - 1)
    bar_w = 5.6

    bars = []
    for index, value in enumerate(totals):
        centre = BOARD_X0 + index * step
        x = centre - bar_w / 2
        if value <= 0:
            bars.append(f'<rect x="{x:.1f}" y="{base - 1.5:.1f}" width="{bar_w:.1f}"'
                        f' height="1.5" rx=".75" fill="{p["grid"]}"/>')
            continue
        h = height * (value / (peak or 1)) ** 0.62
        bars.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{bar_w:.1f}"'
                    f' height="{h:.1f}" rx="2.6" fill="url(#barsv)"/>')

    marker = ""
    if peak:
        index = totals.index(peak)
        px = BOARD_X0 + index * step
        py = base - height
        marker = (f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="{p["a1"]}"/>'
                  f'<text x="{px:.1f}" y="{py - 9:.1f}" text-anchor="middle"'
                  f' font-family="{MONO}" font-size="10" letter-spacing="1"'
                  f' fill="{p["ink"]}">{peak}</text>')

    grid = "".join(
        f'<line x1="{BOARD_X0:.0f}" y1="{top + height * i / 4:.1f}"'
        f' x2="{BOARD_X1:.0f}" y2="{top + height * i / 4:.1f}"'
        f' stroke="{p["grid"]}" stroke-width="1"/>' for i in range(1, 4))
    base_line = (f'<line x1="{BOARD_X0:.0f}" y1="{base:.0f}" x2="{BOARD_X1:.0f}"'
                 f' y2="{base:.0f}" stroke="{p["border"]}" stroke-width="1"/>')
    months = _month_row(p, weeks, step, 210, BOARD_X0)

    if motion:
        chart = (grid + base_line + f'<g clip-path="url(#wipe)">{"".join(bars)}{marker}</g>' + months)
    else:
        chart = grid + base_line + "".join(bars) + marker + months

    stats = ""
    columns = [(f'{current}<tspan font-size="15" fill="{p["dim"]}"> d</tspan>', "CURRENT STREAK"),
               (f'{longest}<tspan font-size="15" fill="{p["dim"]}"> d</tspan>', "LONGEST STREAK"),
               (f'{peak}', "PEAK WEEK")]
    for index, (value, label) in enumerate(columns):
        x = 30 + index * 119
        stats += (f'<text x="{x}" y="174" font-family="{MONO}" font-size="9"'
                  f' letter-spacing="1.4" fill="{p["dim"]}">{label}</text>'
                  f'<text x="{x}" y="200" font-family="{SANS}" font-size="26"'
                  f' font-weight="700" fill="{p["ink"]}">{value}</text>')
        if index:
            stats += (f'<line x1="{x - 12}" y1="162" x2="{x - 12}" y2="204"'
                      f' stroke="{p["div"]}" stroke-width="1.1"/>')

    head = (f'<text x="28" y="116" font-family="{SANS}" font-size="68" font-weight="800"'
            f' letter-spacing="-1" fill="url(#ink)">{total:,}</text>'
            f'<text x="30" y="140" font-family="{MONO}" font-size="11" letter-spacing="2.8"'
            f' fill="{p["dim"]}">CONTRIBUTIONS</text>'
            f'<line x1="30" y1="154" x2="318" y2="154" stroke="{p["border"]}" stroke-width="1"/>')

    wipe = _wipe(BOARD_X0 - 10, top - 16, BOARD_X1 - BOARD_X0 + 20, height + 34, 0.9) if motion else ""
    extra = ('<linearGradient id="barsv" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{p["a1"]}"/><stop offset=".55" stop-color="{p["a2"]}"/>'
             f'<stop offset="1" stop-color="{p["a2"]}" stop-opacity=".5"/></linearGradient>' + wipe)

    return _svg(
        p, user, "ACTIVITY &#183; LAST 12 MONTHS", head + stats + chart,
        f"{total} contributions in the last 12 months; current streak {current} days,"
        f" longest streak {longest} days, peak week {peak}.",
        extra_defs=extra)


# ---------------------------------------------------------------------------
# aurora — area + line
# ---------------------------------------------------------------------------


def aurora(p: dict, user: str, weeks: list, days: list, motion: bool) -> str:
    totals = _series(weeks)
    peak, axis_max, scale, step, points = _plot(totals)
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    area = ("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
            + f" L{LEFT + INNER_W:.1f} {TOP + INNER_H} L{LEFT} {TOP + INNER_H} Z")
    length = _polyline_length(points)

    # The halo keeps the line legible where it rides the top of its own fill, and
    # stroke-dashoffset="0" is the settled value: a viewer that ignores SMIL still
    # gets a complete line rather than a half-drawn one.
    halo = (f'<polyline points="{line}" fill="none" stroke="{p["bg"]}"'
            f' stroke-width="5.5" stroke-linejoin="round" stroke-linecap="round"'
            f' opacity=".55"/>')
    draw = (f'<polyline points="{line}" fill="none" stroke="url(#line)"'
            f' stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"'
            f' stroke-dasharray="{length:.0f}" stroke-dashoffset="0">'
            f'<animate attributeName="stroke-dashoffset" from="{length:.0f}" to="0"'
            f' dur="1.15s" fill="freeze"/></polyline>') if motion else (
        f'<polyline points="{line}" fill="none" stroke="url(#line)"'
        f' stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>')

    marker = ""
    if peak:
        px, py = points[totals.index(peak)]
        marker = (f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{p["a1"]}"/>'
                  f'<text x="{px - 10:.0f}" y="{py - 12:.0f}" text-anchor="end"'
                  f' font-family="{MONO}" font-size="10" fill="{p["ink"]}"'
                  f' letter-spacing="1">peak {peak}/week</text>')

    fade = ('<animate attributeName="opacity" from="0" to="1" dur="0.7s" fill="freeze"/>'
            if motion else "")
    return _svg(
        p, user, "ACTIVITY &#183; WEEKLY TOTALS, LAST 12 MONTHS",
        _grid(p, axis_max)
        + f'<path d="{area}" fill="url(#fill)">{fade}</path>'
        + halo + draw + marker
        + f'<line x1="{LEFT}" y1="{TOP + INNER_H}" x2="{LEFT + INNER_W}"'
          f' y2="{TOP + INNER_H}" stroke="{p["border"]}" stroke-width="1"/>'
        + _month_row(p, weeks, step, 214),
        f"Weekly contribution totals for the last 12 months; peak week {peak}.")


# ---------------------------------------------------------------------------
# bars — one column per week
# ---------------------------------------------------------------------------


def bars(p: dict, user: str, weeks: list, days: list, motion: bool) -> str:
    totals = _series(weeks)
    peak, axis_max, scale, step, _ = _plot(totals)
    baseline = TOP + INNER_H
    bar_w = max(2.0, step * 0.62)

    bars_svg = []
    for index, value in enumerate(totals):
        height = value * scale
        x = LEFT + index * step - bar_w / 2
        y = baseline - height
        if value <= 0:
            bars_svg.append(
                f'<rect x="{x:.1f}" y="{baseline - 1.5:.1f}" width="{bar_w:.1f}"'
                f' height="1.5" rx=".75" fill="{p["grid"]}"/>')
            continue
        bars_svg.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{height:.1f}"'
            f' rx="{min(3.0, bar_w / 2):.1f}" fill="url(#bar)"/>')

    marker = ""
    if peak:
        index = totals.index(peak)
        px = LEFT + index * step
        marker = (f'<text x="{px:.0f}" y="{baseline - peak * scale - 10:.0f}"'
                  f' text-anchor="middle" font-family="{MONO}" font-size="10"'
                  f' fill="{p["ink"]}" letter-spacing="1">peak {peak}/week</text>')
    columns = "".join(bars_svg) + marker
    return _svg(
        p, user, "ACTIVITY &#183; ONE COLUMN PER WEEK",
        _grid(p, axis_max)
        + (f'<g clip-path="url(#wipe)">{columns}</g>' if motion else columns)
        + f'<line x1="{LEFT}" y1="{baseline}" x2="{LEFT + INNER_W}" y2="{baseline}"'
          f' stroke="{p["border"]}" stroke-width="1"/>'
        + _month_row(p, weeks, step, 214),
        f"Weekly contribution totals as columns; peak week {peak}.",
        extra_defs=_wipe(LEFT - 8, TOP - 16, INNER_W + 16, INNER_H + 28, 0.85) if motion else "")


# ---------------------------------------------------------------------------
# blocks — the year as a tile grid
# ---------------------------------------------------------------------------


def blocks(p: dict, user: str, weeks: list, days: list, motion: bool) -> str:
    totals = _series(weeks)
    peak = max(totals) if totals else 0
    columns = max((day["week"] for day in days), default=len(weeks) - 1) + 1

    cell, gap, step = 12.0, 4.0, 16.0
    grid_w = columns * step - gap
    x0 = (LEFT + INNER_W - grid_w) / 2
    y0 = 80.0

    ramp = list(p["levels"])
    cuts = sorted({max(1, math.ceil((peak or 1) * fraction))
                   for fraction in (.15, .35, .60, .85)})

    buckets: dict[int, list[dict]] = {}
    for day in days:
        buckets.setdefault(day["week"], []).append(day)

    cells = []
    for week_index, week in sorted(buckets.items()):
        for day in week:
            count = day["contributionCount"]
            level = 0
            for step_index, cut in enumerate(cuts):
                if count >= cut:
                    level = step_index + 1
            x = x0 + week_index * step
            y = y0 + day["dow"] * step
            cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}"'
                         f' rx="2.6" fill="{ramp[level]}"/>')

    marks = _month_marks(weeks) or []
    labels = "".join(
        f'<text x="{x0 + index * step:.0f}" y="{y0 + 7 * step + 20:.0f}"'
        f' font-family="{MONO}" font-size="10" fill="{p["dim"]}" letter-spacing="1">'
        f'{MONTHS[int(month[5:7]) - 1]}</text>' for index, month in marks)

    # The ramp legend lives on the footer line, right-aligned against LIVE's axis.
    more_x = WIDTH - 30 - 30
    squares_x = more_x - 8 - 5 * 17
    less_x = squares_x - 10 - 30
    legend = (f'<text x="{less_x:.0f}" y="231" font-family="{MONO}" font-size="10"'
              f' letter-spacing="1.6" fill="{p["dim"]}">LESS</text>')
    for index in range(5):
        legend += (f'<rect x="{squares_x + index * 17:.0f}" y="221" width="11"'
                   f' height="11" rx="2.6" fill="{ramp[index]}"/>')
    legend += (f'<text x="{more_x:.0f}" y="231" font-family="{MONO}" font-size="10"'
               f' letter-spacing="1.6" fill="{p["dim"]}">MORE</text>')

    return _svg(
        p, user, "ACTIVITY &#183; EVERY DAY, LAST 12 MONTHS",
        (f'<g clip-path="url(#wipe)">{"".join(cells)}</g>' if motion
         else "".join(cells))
        + labels + legend,
        f"Every day of the last 12 months as a tile; peak week {peak}.",
        extra_defs=_wipe(x0 - 2, y0 - 2, grid_w + 4, 7 * step + 4, 0.95) if motion else "")


# ---------------------------------------------------------------------------
# dial — monthly spokes
# ---------------------------------------------------------------------------


def dial(p: dict, user: str, weeks: list, days: list, motion: bool) -> str:
    months = _monthly(weeks)
    values = [total for _, total in months]
    best = max(values) if values else 0
    best_month = months[values.index(best)][0] if best else (months[0][0] if months else "2026-01")
    peak, _axis_max = _axis(_series(weeks))

    cx, cy, inner, outer = 250.0, 140.0, 44.0, 86.0
    span = outer - inner
    ramp = list(p["levels"][1:])

    guides = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{inner + span * (i / 3):.1f}" fill="none"'
        f' stroke="{p["grid"]}" stroke-width="1"/>' for i in range(4))

    # Month names live only in the summary block; around the dial they collided
    # with the card edge. The dial carries the shape, the numbers carry the detail.
    best_index = values.index(best) if best else -1
    spokes = []
    for index, (month, total) in enumerate(months):
        angle = math.radians(-90 + index * 30)
        reach = (total / best * span) if best else 0
        level = 0 if not total else min(4, max(1, math.ceil(total / (best or 1) * 4)))
        colour = ramp[level - 1] if level else p["grid"]
        width = 14 if index == best_index else 11
        x1, y1 = cx + math.cos(angle) * inner, cy + math.sin(angle) * inner
        x2 = cx + math.cos(angle) * (inner + max(reach, 3))
        y2 = cy + math.sin(angle) * (inner + max(reach, 3))
        spokes.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"'
            f' stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>')

    first_month = months[0][0] if months else "2026-01"
    last_month = months[-1][0] if months else first_month
    centre = (f'<text x="{cx:.0f}" y="{cy + 4:.0f}" text-anchor="middle"'
              f' font-family="{MONO}" font-size="9.5" letter-spacing="1.6"'
              f' fill="{p["dim"]}">{MONTHS[int(first_month[5:7]) - 1].upper()}'
              f'&#8211;{MONTHS[int(last_month[5:7]) - 1].upper()}</text>')

    total = sum(_series(weeks))   # the true period total: the spokes are only a
    # breakdown of it, so trimming a partial leading month must not change the number.
    right = (f'<text x="416" y="118" font-family="{SANS}" font-size="46"'
             f' font-weight="800" fill="url(#ink)">{total}</text>'
             f'<text x="{416 + len(str(total)) * 30 + 14}" y="118"'
             f' font-family="{MONO}" font-size="12" letter-spacing="2.5"'
             f' fill="{p["dim"]}">CONTRIBUTIONS</text>'
             f'<text x="416" y="162" font-family="{MONO}" font-size="11"'
             f' letter-spacing="1.4" fill="{p["dim"]}">BEST MONTH'
             f'  <tspan fill="{p["ink"]}">{MONTHS[int(best_month[5:7]) - 1]}'
             f' &#183; {best}</tspan></text>'
             f'<text x="416" y="188" font-family="{MONO}" font-size="11"'
             f' letter-spacing="1.4" fill="{p["dim"]}">PEAK WEEK'
             f'  <tspan fill="{p["ink"]}">{peak}</tspan></text>'
             f'<text x="416" y="214" font-family="{MONO}" font-size="11"'
             f' letter-spacing="1.4" fill="{p["dim"]}">MONTHS SHOWN'
             f'  <tspan fill="{p["ink"]}">{len(months)}</tspan></text>')

    spin = (f'<animateTransform attributeName="transform" type="rotate"'
            f' from="-14 {cx} {cy}" to="0 {cx} {cy}" dur="1s" fill="freeze"/>') if motion else ""
    fade = ('<animate attributeName="opacity" from="0" to="1" dur="0.55s" fill="freeze"/>'
            if motion else "")
    return _svg(
        p, user, "ACTIVITY &#183; LAST 12 MONTHS",
        f'<g>{spin}{fade}{guides}{"".join(spokes)}{centre}</g>' + right,
        f"Monthly contribution spokes; best month {best_month} with {best}.")


# ---------------------------------------------------------------------------
# spark — the shape, nothing else
# ---------------------------------------------------------------------------


def spark(p: dict, user: str, weeks: list, days: list, motion: bool) -> str:
    totals = _series(weeks)
    peak, _axis_max = _axis(totals)
    base, scale = 208.0, 104.0 / (peak or 1)
    step = (WIDTH - 120) / max(1, len(totals) - 1)
    points = [(60 + index * step, base - value * scale)
              for index, value in enumerate(totals)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    area = ("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
            + f" L{WIDTH - 60:.1f} {base:.0f} L60 {base:.0f} Z")
    length = _polyline_length(points)

    halo = (f'<polyline points="{line}" fill="none" stroke="{p["bg"]}"'
            f' stroke-width="6" stroke-linejoin="round" stroke-linecap="round"'
            f' opacity=".55"/>')
    draw = (f'<polyline points="{line}" fill="none" stroke="url(#line)"'
            f' stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'
            f' stroke-dasharray="{length:.0f}" stroke-dashoffset="0">'
            f'<animate attributeName="stroke-dashoffset" from="{length:.0f}" to="0"'
            f' dur="1.2s" fill="freeze"/></polyline>') if motion else (
        f'<polyline points="{line}" fill="none" stroke="url(#line)"'
        f' stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')

    fade = ('<animate attributeName="opacity" from="0" to="1" dur="0.6s" fill="freeze"/>'
            if motion else "")
    total = sum(totals)
    return _svg(
        p, user, "ACTIVITY &#183; LAST 12 MONTHS",
        f'<text x="60" y="92" font-family="{SANS}" font-size="46" font-weight="800"'
        f' fill="url(#ink)">{total}</text>'
        + f'<text x="{60 + len(str(total)) * 30 + 14}" y="92" font-family="{MONO}"'
          f' font-size="12" letter-spacing="2.5" fill="{p["dim"]}">CONTRIBUTIONS</text>'
        + f'<text x="{WIDTH - 60}" y="92" text-anchor="end" font-family="{MONO}"'
          f' font-size="11" letter-spacing="1.6" fill="{p["dim"]}">PEAK {peak}/WEEK</text>'
        + f'<path d="{area}" fill="url(#fill)">{fade}</path>'
        + halo + draw
        + f'<line x1="60" y1="{base:.0f}" x2="{WIDTH - 60}" y2="{base:.0f}"'
          f' stroke="{p["border"]}" stroke-width="1"/>',
        f"Contribution trend for the last 12 months; peak week {peak}.")


RENDERERS = {"board": board, "aurora": aurora, "bars": bars, "blocks": blocks,
             "dial": dial, "spark": spark}


def render(style: str, palette: dict, user: str, weeks: list, days: list,
           motion: bool, summary: tuple[int, int, int] | None = None) -> str:
    """Dispatch to one design; unknown names fall back to the default."""
    if style == "board" or style not in RENDERERS:
        return board(palette, user, weeks, days, motion, summary)
    return RENDERERS[style](palette, user, weeks, days, motion)
