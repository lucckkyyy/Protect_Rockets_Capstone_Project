"""Pip, the Aware Rockets cadet penguin: an original mascot drawn as inline SVG.

Three moods:
  think  - head tilted, eyes up, one wing on the chin, "Hmm..." thought cloud
  happy  - wings up, smiling, sparkles, "Hooray!" speech bubble
  sad    - drooping wings, tear, frown, "Oh no..." speech bubble
"""
from __future__ import annotations

MOODS = ("think", "happy", "sad")

BLUE, DARK, NAVY, GOLD, WHITE = "#3556C8", "#2A44A0", "#0B1530", "#F5B700", "#F4F7FF"
FONT = "Poppins,Segoe UI,Arial,sans-serif"


def _wing(cx: float, cy: float, angle: float) -> str:
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="8" ry="20" fill="{DARK}" '
            f'transform="rotate({angle} {cx} {cy})"/>')


def _eye(cx: float, cy: float, px: float, py: float) -> str:
    return (f'<circle cx="{cx}" cy="{cy}" r="5.6" fill="#fff" stroke="{NAVY}" stroke-width="1.2"/>'
            f'<circle cx="{px}" cy="{py}" r="3" fill="{NAVY}"/>'
            f'<circle cx="{px + 1}" cy="{py - 1.2}" r="1" fill="#fff"/>')


def _line(d: str, width: float = 2.2) -> str:
    return (f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="{width}" '
            f'stroke-linecap="round"/>')


def _bubble(text: str) -> str:
    return (f'<rect x="100" y="8" width="66" height="30" rx="14" fill="#fff"/>'
            f'<path d="M104 33 L94 46 L116 36 Z" fill="#fff"/>'
            f'<text x="133" y="28" text-anchor="middle" font-family="{FONT}" font-weight="700" '
            f'font-size="15" fill="{NAVY}">{text}</text>')


def _cloud(text: str) -> str:
    return (f'<circle cx="94" cy="50" r="2.6" fill="#fff"/><circle cx="99" cy="42" r="3.6" fill="#fff"/>'
            f'<ellipse cx="132" cy="24" rx="31" ry="17" fill="#fff"/>'
            f'<text x="132" y="30" text-anchor="middle" font-family="{FONT}" font-weight="700" '
            f'font-size="16" fill="{NAVY}">{text}</text>')


def _sparkle(x: float, y: float) -> str:
    return (f'<path d="M{x} {y - 7} l2 5 5 2 -5 2 -2 5 -2 -5 -5 -2 5 -2z" fill="{GOLD}"/>')


_POSES = {
    "think": {
        "tilt": 8, "lift": -2,
        "eyes": _eye(51, 46, 52.6, 43.6) + _eye(69, 46, 70.6, 43.6),
        "face": _line("M44 38 L55 39") + _line("M64 36 L75 32") + _line("M54 63 Q57 61 60 63 T66 63", 2),
        "wings": _wing(29, 90, 12) + _wing(82, 76, -50),
        "extra": _cloud("Hmm..."),
    },
    "happy": {
        "tilt": 0, "lift": 0,
        "eyes": _line("M45 48 Q51 40 57 48", 2.8) + _line("M63 48 Q69 40 75 48", 2.8),
        "face": ('<circle cx="42" cy="54" r="3.6" fill="#FF8FA3" opacity=".75"/>'
                 '<circle cx="78" cy="54" r="3.6" fill="#FF8FA3" opacity=".75"/>'
                 + _line("M50 60 Q60 72 70 60", 2.4)),
        "wings": _wing(24, 76, -35) + _wing(96, 76, 35),
        "extra": _bubble("Hooray!") + _sparkle(12, 26) + _sparkle(22, 8) + _sparkle(108, 70),
    },
    "sad": {
        "tilt": -4, "lift": 2,
        "eyes": _eye(51, 47, 51, 49.4) + _eye(69, 47, 69, 49.4),
        "face": (_line("M44 42 L55 38") + _line("M65 38 L76 42")
                 + f'<path d="M45 54 Q41 60 45 62 Q49 60 45 54 Z" fill="#7FD0FF"/>'
                 + _line("M53 64 Q60 58 67 64", 2.2)),
        "wings": _wing(30, 93, 8) + _wing(90, 93, -8),
        "extra": _bubble("Oh no..."),
    },
}


def svg(mood: str = "think", width: int = 150) -> str:
    """Return Pip as a single-line inline SVG string (no blank lines, safe for st.markdown)."""
    if mood not in _POSES:
        raise ValueError(f"unknown mood {mood!r}; choose from {MOODS}")
    p = _POSES[mood]
    parts = [
        f'<svg class="pip-svg" viewBox="0 0 170 130" width="{width}" xmlns="http://www.w3.org/2000/svg" '
        f'role="img" aria-label="Pip the penguin looks {mood}">',
        '<ellipse cx="60" cy="126" rx="46" ry="3" fill="#000" opacity=".25"/>',
        f'<ellipse cx="45" cy="123" rx="11" ry="5" fill="{GOLD}"/><ellipse cx="75" cy="123" rx="11" ry="5" fill="{GOLD}"/>',
        f'<circle cx="60" cy="90" r="33" fill="{BLUE}"/><ellipse cx="60" cy="96" rx="22" ry="26" fill="{WHITE}"/>',
        f'<g transform="translate(0 {p["lift"]}) rotate({p["tilt"]} 60 60)">',
        f'<circle cx="60" cy="42" r="26" fill="{BLUE}"/><ellipse cx="60" cy="48" rx="19" ry="17" fill="{WHITE}"/>',
        p["eyes"],
        f'<polygon points="54,52 66,52 60,60" fill="{GOLD}"/>',
        p["face"],
        f'<path d="M36 27 Q36 4 60 4 Q84 4 84 27 Z" fill="{NAVY}" stroke="{GOLD}" stroke-width="2"/>',
        f'<rect x="34" y="24" width="52" height="5" rx="2.5" fill="{GOLD}"/>',
        f'<text x="60" y="21" text-anchor="middle" font-size="12" fill="{GOLD}">&#9733;</text>',
        '</g>',
        f'<path d="M36 66 Q60 78 84 66 L82 74 Q60 86 38 74 Z" fill="{GOLD}"/>',
        f'<rect x="70" y="72" width="9" height="20" rx="3" fill="{GOLD}" transform="rotate(-8 74 72)"/>',
        p["wings"],
        p["extra"],
        '</svg>',
    ]
    return "".join(parts)


def html(mood: str, width: int = 150) -> str:
    """Pip wrapped in a div whose class drives the CSS animation for that mood."""
    return f'<div class="pip {mood}">{svg(mood, width)}</div>'
