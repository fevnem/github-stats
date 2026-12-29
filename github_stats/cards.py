"""Shared card chrome and the streak card.

Every card the service draws is the same object: a rounded near-black surface with
a soft accent aura, an overline title at the top-left, a pulsing LIVE dot at the
top-right, and `github.com/USER` along the bottom edge. The chrome lives here once
so the activity designs, the field and the streak card cannot drift apart.
"""

from __future__ import annotations

import html

from github_stats.config import MONO, SANS

RADIUS = 16
STREAK_W, STREAK_H = 520, 200


def chrome_open(p: dict, width: int, height: int, extra_defs: str = "") -> str:
    """Background, aura and the rounded clip. Everything drawn goes inside."""
    dark = p.get("mode", "dark") != "light"
    aura = 0.22 if dark else 0.09
    return f'''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{p['bg0']}"/><stop offset="1" stop-color="{p['bg1']}"/>
</linearGradient>
<radialGradient id="aura" cx=".88" cy="-.08" r=".92">
  <stop offset="0" stop-color="{p['a2']}" stop-opacity="{aura}"/>
  <stop offset=".62" stop-color="{p['a2']}" stop-opacity="0"/>
</radialGradient>
<linearGradient id="ink" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{p['a1']}"/><stop offset=".6" stop-color="{p['a2']}"/>
  <stop offset="1" stop-color="{p['a3']}"/>
</linearGradient>
<filter id="dotglow" x="-300%" y="-300%" width="700%" height="700%">
  <feGaussianBlur stdDeviation="2" result="g"/>
  <feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<clipPath id="card"><rect width="{width}" height="{height}" rx="{RADIUS}"/></clipPath>
{extra_defs}</defs>
<g clip-path="url(#card)">
<rect width="{width}" height="{height}" fill="url(#bg)"/>
<rect width="{width}" height="{height}" fill="url(#aura)"/>'''


def chrome_close(p: dict, width: int, height: int) -> str:
    return (f'</g>\n<rect x=".7" y=".7" width="{width - 1.4}" height="{height - 1.4}" rx="{RADIUS}" '
            f'fill="none" stroke="{p["border"]}" stroke-width="1.4"/>')


def header(p: dict, title: str, width: int) -> str:
    """Overline top-left; LIVE with a pulsing dot top-right."""
    return (f'<text x="30" y="38" font-family="{MONO}" font-size="11" letter-spacing="2.6" '
            f'fill="{p["dim"]}">{title}</text>'
            f'<circle cx="{width - 75}" cy="34" r="3" fill="{p["a3"]}" filter="url(#dotglow)">'
            f'<animate attributeName="opacity" values="1;.25;1" dur="2.6s" repeatCount="indefinite"/>'
            f'</circle>'
            f'<text x="{width - 30}" y="38" text-anchor="end" font-family="{MONO}" font-size="10" '
            f'letter-spacing="2.2" fill="{p["dim"]}">LIVE</text>')


def footer(p: dict, user: str, height: int) -> str:
    return (f'<text x="30" y="{height - 18}" font-family="{MONO}" font-size="10.5" '
            f'letter-spacing="1.2" fill="{p["dim"]}">github.com/{html.escape(user)}</text>')


def streak_card(palette: dict, user: str, total: int, current: int,
                longest: int) -> str:
    """One row, three columns, the accent gradient across all three numerals."""
    p = palette
    width, height = STREAK_W, STREAK_H
    span = (width - 60) / 3
    columns = [(total, "TOTAL CONTRIBUTIONS"),
               (current, "CURRENT STREAK"),
               (longest, "LONGEST STREAK")]

    parts: list[str] = []
    for index, (value, label) in enumerate(columns):
        centre = 30 + span * (index + 0.5)
        parts.append(
            f'<text x="{centre:.1f}" y="120" text-anchor="middle" font-family="{SANS}"'
            f' font-size="46" font-weight="800" fill="url(#ink)">{value}</text>'
            f'<text x="{centre:.1f}" y="145" text-anchor="middle" font-family="{MONO}"'
            f' font-size="9.5" letter-spacing="1.5" fill="{p["dim"]}">{label}</text>')
        if index:
            x = 30 + span * index
            parts.append(
                f'<line x1="{x:.1f}" y1="84" x2="{x:.1f}" y2="148"'
                f' stroke="{p["div"]}" stroke-width="1.1"/>')

    top = ('<linearGradient id="top" x1="0" y1="0" x2="1" y2="0">'
           f'<stop offset="0" stop-color="{p["a1"]}" stop-opacity="0"/>'
           f'<stop offset=".5" stop-color="{p["a2"]}"/>'
           f'<stop offset="1" stop-color="{p["a3"]}" stop-opacity="0"/></linearGradient>')

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"'
        f' width="{width}" height="{height}" role="img" aria-labelledby="st sd">\n'
        f'<title id="st">Contribution streak</title>\n'
        f'<desc id="sd">{total} contributions, current streak {current} days,'
        f' longest streak {longest} days.</desc>\n'
        + chrome_open(p, width, height, top) + '\n'
        + f'<rect width="{width}" height="2.5" fill="url(#top)"/>\n'
        + header(p, "CONTRIBUTION STREAK", width) + '\n'
        + "\n".join(parts) + '\n'
        + footer(p, user, height) + '\n'
        + chrome_close(p, width, height) + '\n</svg>\n')
