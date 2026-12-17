"""Original house illustrations for news stories.

These covers are generated from a story's topic, source and headline only.
The source photograph is never loaded, traced, or used as a reference.
"""
from __future__ import annotations

import hashlib
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


PALETTES = {
    "security": ("#081c26", "#0e4f5c", "#f2a33a", "#f7ead4"),
    "policy": ("#101a38", "#243b6b", "#d8b36a", "#f4efe2"),
    "research": ("#062b2a", "#0f766e", "#e9b949", "#f3efe3"),
    "products": ("#2b1712", "#9a3412", "#f0b35b", "#f8f0df"),
    "campus": ("#14251e", "#3f6b4f", "#d6b36a", "#f3f0e4"),
    "ai": ("#071f2b", "#0e7490", "#f0b35b", "#f3f0e6"),
    "default": ("#101d26", "#155e63", "#d9a441", "#f3efe4"),
    # Alternate colour families keep adjacent cards from looking identical.
    "steel": ("#101820", "#34495e", "#e3b341", "#f2efe9"),
    "ocean": ("#061826", "#0b4f6c", "#f2b544", "#f1eee7"),
    "forest": ("#071f18", "#1e5b46", "#d8b36a", "#f3f0e6"),
    "plum": ("#1a1024", "#4a1d5e", "#efb35e", "#f4eee8"),
    "indigo": ("#111a42", "#334e9e", "#d7b36a", "#f4efe5"),
    "rust": ("#26130e", "#7c2d12", "#eab676", "#f8f0e4"),
    "burgundy": ("#2a1018", "#6b1d33", "#e4b363", "#f5ece6"),
    "sand": ("#2b2115", "#7a5a36", "#e7c27a", "#f7f1e4"),
    "media": ("#101a2d", "#3b4f8a", "#e6a94d", "#f2eff1"),
    "finance": ("#101820", "#345b4a", "#d9b45a", "#f3f0e5"),
    "health": ("#241018", "#7a2438", "#e6b35e", "#f7efe8"),
    "climate": ("#102019", "#3f6b43", "#d8b36a", "#f3f0e2"),
    "math": ("#111a3a", "#3d4f9b", "#d9b45a", "#f3efe5"),
    "robot": ("#151c24", "#455a6b", "#d8b36a", "#f2efe8"),
}
PALETTE_FAMILIES = {
    "security": ("security", "steel", "ocean", "plum"),
    "policy": ("policy", "indigo", "steel"),
    "research": ("research", "forest", "ocean", "sand"),
    "products": ("products", "rust", "sand"),
    "campus": ("campus", "forest", "burgundy"),
    "ai": ("ai", "ocean", "indigo", "media"),
    "default": ("default", "ocean", "forest", "plum", "indigo", "rust"),
    "chat": ("ai", "ocean", "indigo", "plum"),
    "globe": ("security", "policy", "indigo", "steel"),
    "human": ("security", "burgundy", "plum"),
    "lock": ("security", "steel", "plum"),
    "city": ("policy", "indigo", "steel"),
    "timeline": ("policy", "indigo", "sand", "steel"),
    "media": ("media", "indigo", "ocean"),
    "finance": ("finance", "sand", "indigo"),
    "health": ("health", "burgundy", "plum"),
    "climate": ("climate", "forest", "sand"),
    "math": ("math", "indigo", "plum"),
    "robot": ("robot", "steel", "burgundy"),
    "molecule": ("research", "forest", "ocean"),
    "chip": ("robot", "steel", "indigo"),
    "network": ("default", "ocean", "forest", "plum"),
}
TOPIC_LABELS = {
    "security": "SECURITY",
    "policy": "POLICY",
    "research": "RESEARCH",
    "products": "PRODUCTS",
    "campus": "CAMPUS",
    "ai": "ARTIFICIAL INTELLIGENCE",
}
FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "C:/Windows/Fonts",
]
SERIF_FILES = ["georgiab.ttf", "DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"]
SANS_FILES = ["arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
REGULAR_FILES = ["arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"]


def _font(kind, size):
    files = {"serif": SERIF_FILES, "sans": SANS_FILES, "regular": REGULAR_FILES}[kind]
    for directory in FONT_DIRS:
        for name in files:
            path = os.path.join(directory, name)
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except OSError:
                    pass
    return ImageFont.load_default()


def _mix(a, b, amount):
    """Blend two #rrggbb colours."""
    a = tuple(int(a[i:i + 2], 16) for i in (1, 3, 5))
    b = tuple(int(b[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


def _hex(color):
    if isinstance(color, tuple):
        return tuple(color[:3])
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def _wrap(draw, text, font, max_width, max_lines=3):
    words = (text or "").split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textlength(candidate, font=font) <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
            if len(lines) == max_lines:
                break
    if current and len(lines) < max_lines:
        lines.append(current)
    return lines[:max_lines]


def _choose_motif(title):
    text = (title or "").lower()
    if "quantum computer" in text:
        return "chip"
    if any(word in text for word in ("scientist", "scientific", "science")):
        return "molecule"
    if any(word in text for word in ("review", "year in", "recap", "roundup", "what happened")):
        return "timeline"
    if any(word in text for word in ("quantum", "encrypt", "cryptograph", "lock", "security", "secure",
                                     "detector", "watermark", "trust", "fraud", "phishing", "threat")):
        return "lock"
    if any(word in text for word in ("race", "china", "u.s.", "global race", "rival camps", "camps")):
        return "globe"
    if any(word in text for word in ("invest", "funding", "market", "money", "startup", "business",
                                     "revenue", "valuation", "economy", "pricing", "job", "wage",
                                     "chart", "charts", "billion", "pay")):
        return "finance"
    if any(word in text for word in ("music", "audio", "speech", "transcription", "video", "youtube",
                                     "podcast", "song", "sound", "gaming", "game")):
        return "media"
    if any(word in text for word in ("gemini", "conversation", "chat", "api", "developer", "instruction")):
        return "chat"
    if any(word in text for word in ("pregnancy", "health", "medical", "hospital", "patient", "disease", "birth", "biomed", "medicine")):
        return "health"
    if any(word in text for word in ("extinction", "human", "control", "risk", "warn", "doom",
                                     "fear", "violence", "harm", "responsible")):
        return "human"
    if any(word in text for word in ("regulation", "protest", "london", "street", "government", "law",
                                     "san francisco", "city", "congress", "schumer", "election", "vote")):
        return "city"
    if any(word in text for word in ("climate", "energy", "emissions", "environment", "sustainability",
                                     "weed", "pesticide", "farm", "crop", "laser", "agriculture",
                                     "power", "grid", "datacenter", "data center", "pollution")):
        return "climate"
    if any(word in text for word in ("robot", "humanoid", "robotics", "toy", "drone")):
        return "robot"
    if any(word in text for word in ("maths", "math", "conjecture", "theorem", "proof", "equation", "geometry")):
        return "math"
    if any(word in text for word in ("protein", "molecule", "research")):
        return "molecule"
    if any(word in text for word in ("chip", "gpu", "processor", "computer", "model", "coding",
                                     "software", "agent", "nvidia", "gpt", "llm")):
        return "chip"
    return "network"


def _draw_motif(draw, motif, cx, cy, accent, paper, mid, rng, small_font):
    """Draw a semantic, original line-art scene on the right side."""
    A, P, M = _hex(accent), _hex(paper), _hex(mid)
    faint = M + (110,)

    def dot(x, y, r, color, alpha=220):
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color + (alpha,))

    if motif == "globe":
        r = 150
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=P + (220,), width=4)
        draw.pieslice((cx - r, cy - r, cx + r, cy + r), 90, 270, fill=A + (42,))
        draw.pieslice((cx - r, cy - r, cx + r, cy + r), 270, 450, fill=P + (20,))
        draw.line((cx, cy - r, cx, cy + r), fill=A + (230,), width=3)
        for frac in (-0.62, -0.28, 0.28, 0.62):
            rr = int(r * (1 - abs(frac) * .18))
            yy = int(cy + frac * r)
            draw.arc((cx - rr, yy - 28, cx + rr, yy + 28), 0, 180, fill=P + (135,), width=2)
        for frac in (-0.55, 0.0, 0.55):
            x = int(cx + frac * r)
            draw.arc((x - 30, cy - r, x + 30, cy + r), 90, 270, fill=P + (110,), width=2)
        # Two blocs pulling in opposite directions.
        for side, label in ((-1, "US"), (1, "CN")):
            bx = cx + side * 225
            for i in range(6):
                dot(bx + rng.randint(-24, 24), cy - 55 + i * 22, 5, A, 210)
            draw.text((bx - 18, cy + 90), label, font=small_font, fill=P + (220,))
        draw.line((cx - 190, cy + 122, cx + 190, cy + 122), fill=A + (180,), width=2)
        draw.text((cx - 63, cy + 133), "GLOBAL RACE", font=small_font, fill=P + (165,))

    elif motif == "lock":
        # Quantum-safe lock: a padlock surrounded by atomic orbits.
        for rr in (176, 143, 110):
            draw.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=A + (115,), width=2)
        for angle in (0, 60, 120):
            draw.arc((cx - 165, cy - 92, cx + 165, cy + 92), angle, angle + 210, fill=P + (105,), width=2)
        body = (cx - 88, cy - 14, cx + 88, cy + 128)
        draw.rounded_rectangle(body, radius=18, fill=A + (64,), outline=A + (245,), width=4)
        draw.arc((cx - 58, cy - 112, cx + 58, cy + 8), 180, 360, fill=P + (235,), width=11)
        draw.ellipse((cx - 20, cy + 37, cx + 20, cy + 77), fill=P + (245,))
        draw.rectangle((cx - 7, cy + 67, cx + 7, cy + 104), fill=P + (245,))
        draw.text((cx - 55, cy + 143), "QUANTUM-SAFE", font=small_font, fill=P + (175,))

    elif motif == "human":
        # A person under a protective control ring, with an explicit risk mark.
        draw.ellipse((cx - 164, cy - 164, cx + 164, cy + 164), outline=A + (145,), width=2)
        draw.arc((cx - 144, cy - 144, cx + 144, cy + 144), 210, 510, fill=P + (170,), width=5)
        draw.ellipse((cx - 54, cy - 124, cx + 54, cy - 16), outline=P + (240,), width=5)
        draw.arc((cx - 104, cy - 4, cx + 104, cy + 154), 180, 360, fill=P + (240,), width=5)
        for i in range(4):
            dot(cx - 122 + i * 81, cy + 45, 4, A, 190)
        # warning mark
        wx, wy = cx + 114, cy + 82
        draw.polygon([(wx, wy - 36), (wx + 36, wy + 28), (wx - 36, wy + 28)],
                     outline=A + (235,), width=3)
        draw.line((wx, wy - 13, wx, wy + 8), fill=A + (245,), width=4)
        dot(wx, wy + 17, 2, A, 245)
        draw.text((cx - 77, cy + 171), "HUMAN CONTROL", font=small_font, fill=P + (170,))

    elif motif == "city":
        # A stylised London skyline with a public demonstration below it.
        base = cy + 112
        draw.line((cx - 250, base, cx + 245, base), fill=P + (210,), width=3)
        buildings = [(-235, 36, 96), (-186, 28, 70), (-145, 42, 124), (-91, 25, 88),
                     (8, 28, 72), (48, 40, 116), (100, 26, 84), (138, 34, 104), (186, 30, 66)]
        for offset, width, height in buildings:
            x = cx + offset
            draw.rectangle((x, base - height, x + width, base), outline=P + (180,), width=2)
        # clock tower
        tower_x = cx - 38
        draw.rectangle((tower_x, base - 205, tower_x + 48, base), fill=A + (40,), outline=P + (225,), width=3)
        draw.polygon([(tower_x - 6, base - 205), (tower_x + 24, base - 246), (tower_x + 54, base - 205)],
                     fill=A + (210,))
        draw.ellipse((tower_x + 8, base - 177, tower_x + 40, base - 145), outline=P + (235,), width=2)
        draw.line((tower_x + 24, base - 161, tower_x + 24, base - 153), fill=P + (235,), width=2)
        # crowd and placards
        for i, x in enumerate(range(cx - 198, cx + 210, 34)):
            draw.ellipse((x - 6, base + 15, x + 6, base + 27), fill=P + (200,))
            draw.line((x, base + 27, x, base + 55), fill=P + (170,), width=3)
            if i % 2 == 0:
                draw.rectangle((x + 2, base + 2, x + 27, base + 18), fill=A + (120,), outline=A + (210,), width=1)
        draw.text((cx - 65, base + 72), "PUBLIC VOICE", font=small_font, fill=P + (175,))

    elif motif == "chat":
        # Two conversational panels with direct controls.
        left = (cx - 192, cy - 140, cx + 44, cy + 38)
        right = (cx - 35, cy - 25, cx + 192, cy + 145)
        draw.rounded_rectangle(left, radius=22, fill=A + (55,), outline=A + (235,), width=3)
        draw.rounded_rectangle(right, radius=22, fill=P + (28,), outline=P + (210,), width=3)
        draw.polygon([(cx - 145, cy + 39), (cx - 112, cy + 39), (cx - 150, cy + 72)], fill=A + (235,))
        draw.polygon([(cx + 108, cy + 145), (cx + 137, cy + 145), (cx + 150, cy + 178)], fill=P + (210,))
        for i in range(3):
            draw.rounded_rectangle((cx - 154, cy - 95 + i * 34, cx + 4, cy - 85 + i * 34),
                                   radius=5, fill=P + (85 + i * 18,))
        for i in range(2):
            draw.rounded_rectangle((cx - 20, cy + 28 + i * 30, cx + 150, cy + 38 + i * 30),
                                   radius=5, fill=P + (105,))
        # control sliders
        for i, (yy, pos) in enumerate(((cy + 198, .28), (cy + 224, .72))):
            draw.line((cx - 150, yy, cx + 150, yy), fill=P + (120,), width=3)
            draw.ellipse((cx - 150 + 300 * pos - 8, yy - 8, cx - 150 + 300 * pos + 8, yy + 8),
                         fill=A + (240,))
        draw.text((cx - 40, cy + 244), "IN CONVERSATION", font=small_font, fill=P + (170,))

    elif motif == "timeline":
        # A year/week in review: a clean editorial timeline, not a generic network.
        draw.rounded_rectangle((cx - 180, cy - 150, cx + 180, cy + 120), radius=18,
                               outline=P + (115,), width=2)
        axis_x = cx - 120
        draw.line((axis_x, cy - 112, axis_x, cy + 82), fill=P + (150,), width=3)
        labels = ("JAN", "JUN", "DEC")
        highlights = (36, 92, 148)
        for i, (label, height) in enumerate(zip(labels, highlights)):
            yy = cy - 92 + i * 82
            draw.ellipse((axis_x - 9, yy - 9, axis_x + 9, yy + 9), fill=A + (240,))
            draw.line((axis_x + 14, yy, axis_x + 38, yy), fill=P + (140,), width=2)
            draw.text((axis_x + 46, yy - 8), label, font=small_font, fill=P + (175,))
            draw.rounded_rectangle((axis_x + 96, yy - 24, axis_x + 96 + height, yy + 24),
                                   radius=5, fill=A + (50 + i * 20,), outline=A + (180,), width=1)
        draw.line((axis_x + 96, cy + 82, cx + 155, cy + 82), fill=P + (130,), width=2)
        draw.text((cx - 68, cy + 150), "THE YEAR IN REVIEW", font=small_font, fill=P + (175,))

    elif motif == "finance":
        # Markets and investment: a compact candlestick chart with a result line.
        draw.rectangle((cx - 170, cy - 148, cx + 170, cy + 118), outline=P + (105,), width=2)
        for i in range(4):
            draw.line((cx - 170, cy - 80 + i * 48, cx + 170, cy - 80 + i * 48), fill=P + (35,), width=1)
        heights = [42, 78, 58, 112, 88, 136, 104]
        for i, height in enumerate(heights):
            x = cx - 142 + i * 45
            top = cy + 92 - height
            draw.line((x, top, x, cy + 102), fill=P + (180,), width=2)
            draw.rectangle((x - 12, top + 12, x + 12, top + height - 8),
                           fill=A + (70 + i * 9,), outline=A + (225,), width=2)
        line_points = [(cx - 142, cy + 12), (cx - 97, cy - 24), (cx - 52, cy + 4),
                       (cx - 7, cy - 54), (cx + 38, cy - 35), (cx + 83, cy - 82), (cx + 128, cy - 72)]
        draw.line(line_points, fill=P + (225,), width=4, joint="curve")
        draw.ellipse((cx + 112, cy - 157, cx + 166, cy - 103), fill=A + (210,), outline=P + (220,), width=2)
        draw.text((cx + 130, cy - 141), "$", font=_font("sans", 28), fill=P)
        draw.text((cx - 57, cy + 148), "MARKETS / CAPITAL", font=small_font, fill=P + (170,))

    elif motif == "media":
        # Music, audio and video: a play button with a live waveform.
        draw.rounded_rectangle((cx - 180, cy - 122, cx + 180, cy + 92), radius=22,
                               outline=P + (130,), width=2)
        draw.ellipse((cx - 66, cy - 92, cx + 66, cy + 40), fill=A + (55,), outline=P + (235,), width=3)
        draw.polygon([(cx - 18, cy - 52), (cx - 18, cy + 2), (cx + 37, cy - 25)], fill=P + (235,))
        bars = [22, 48, 30, 64, 42, 78, 36, 56, 24]
        for i, height in enumerate(bars):
            x = cx - 144 + i * 36
            draw.line((x, cy + 58, x, cy + 58 + height), fill=A + (95 + i * 12,), width=7)
        draw.text((cx - 39, cy + 148), "MEDIA / AUDIO", font=small_font, fill=P + (170,))

    elif motif == "health":
        # Health and pregnancy: a heartbeat, a protective ring and a medical cross.
        for rr in (170, 138):
            draw.arc((cx - rr, cy - rr, cx + rr, cy + rr), 25, 325, fill=A + (105,), width=2)
        heart = [(cx, cy + 92), (cx - 78, cy + 18), (cx - 78, cy - 42),
                 (cx - 34, cy - 76), (cx, cy - 38), (cx + 34, cy - 76),
                 (cx + 78, cy - 42), (cx + 78, cy + 18)]
        draw.polygon(heart, outline=P + (235,), width=5)
        draw.line((cx - 160, cy + 7, cx - 92, cy + 7, cx - 66, cy - 30,
                   cx - 34, cy + 48, cx - 4, cy + 7, cx + 166, cy + 7),
                  fill=A + (235,), width=4)
        draw.rounded_rectangle((cx + 115, cy - 150, cx + 165, cy - 38), radius=8,
                               outline=A + (235,), width=3)
        draw.rectangle((cx + 132, cy - 132, cx + 148, cy - 56), fill=A + (220,))
        draw.rectangle((cx + 114, cy - 102, cx + 166, cy - 86), fill=A + (220,))
        draw.text((cx - 73, cy + 178), "HEALTH SIGNAL", font=small_font, fill=P + (170,))

    elif motif == "math":
        # Mathematics: a proof grid, geometry and a clean result mark.
        draw.rectangle((cx - 170, cy - 150, cx + 170, cy + 150), outline=P + (100,), width=2)
        for i in range(-3, 4):
            draw.line((cx - 170, cy + i * 38, cx + 170, cy + i * 38), fill=P + (45,), width=1)
            draw.line((cx + i * 38, cy - 150, cx + i * 38, cy + 150), fill=P + (45,), width=1)
        draw.ellipse((cx - 120, cy - 100, cx + 20, cy + 40), outline=A + (225,), width=4)
        draw.polygon([(cx - 58, cy + 112), (cx + 112, cy + 112), (cx + 112, cy - 58)],
                     outline=P + (220,), width=4)
        draw.line((cx - 58, cy + 112, cx + 112, cy - 58), fill=A + (190,), width=2)
        draw.arc((cx + 25, cy - 118, cx + 118, cy - 25), 180, 360, fill=A + (235,), width=4)
        draw.text((cx - 55, cy + 178), "PROOF / MATHS", font=small_font, fill=P + (170,))

    elif motif == "climate":
        # Climate and energy: a leaf inside a warming planet ring.
        draw.ellipse((cx - 158, cy - 158, cx + 158, cy + 158), outline=P + (120,), width=3)
        draw.arc((cx - 132, cy - 132, cx + 132, cy + 132), 200, 510, fill=A + (235,), width=5)
        leaf = [(cx - 92, cy + 102), (cx - 30, cy - 105), (cx + 105, cy - 77),
                (cx + 72, cy + 88)]
        draw.polygon(leaf, fill=A + (55,), outline=P + (230,), width=4)
        draw.line((cx - 70, cy + 80, cx + 74, cy - 68), fill=A + (235,), width=4)
        for i in range(4):
            draw.line((cx - 32 + i * 22, cy - 20 - i * 18, cx + 6 + i * 22, cy + 8 - i * 18),
                      fill=P + (180,), width=2)
        draw.text((cx - 63, cy + 178), "CLIMATE SIGNAL", font=small_font, fill=P + (170,))

    elif motif == "robot":
        # Robotics: a friendly machine head, clearly distinct from a person.
        draw.rounded_rectangle((cx - 125, cy - 105, cx + 125, cy + 95), radius=28,
                               fill=A + (45,), outline=P + (230,), width=4)
        draw.line((cx, cy - 105, cx, cy - 152), fill=P + (220,), width=4)
        draw.ellipse((cx - 10, cy - 166, cx + 10, cy - 146), fill=A + (235,))
        for ex in (-52, 52):
            draw.ellipse((cx + ex - 21, cy - 39, cx + ex + 21, cy + 3), outline=P + (235,), width=3)
            draw.ellipse((cx + ex - 7, cy - 25, cx + ex + 7, cy - 11), fill=A + (245,))
        for i in range(4):
            draw.line((cx - 38 + i * 25, cy + 42, cx - 30 + i * 25, cy + 42),
                      fill=P + (210,), width=3)
        for side in (-1, 1):
            draw.line((cx + side * 125, cy - 45, cx + side * 162, cy - 45), fill=P + (180,), width=4)
        draw.text((cx - 45, cy + 178), "MACHINE", font=small_font, fill=P + (170,))

    elif motif == "molecule":
        # Research / health / science: a connected molecule with a data ring.
        points = [(cx - 125, cy - 75), (cx - 72, cy - 138), (cx + 38, cy - 118),
                  (cx + 122, cy - 46), (cx + 76, cy + 78), (cx - 36, cy + 128),
                  (cx - 130, cy + 52), (cx + 2, cy + 2)]
        for i, (x1, y1) in enumerate(points[:-1]):
            x2, y2 = points[(i + 1) % (len(points) - 1)]
            draw.line((x1, y1, x2, y2), fill=P + (120,), width=2)
        for i, (x, y) in enumerate(points):
            draw.ellipse((x - (17 if i == 7 else 11), y - (17 if i == 7 else 11),
                          x + (17 if i == 7 else 11), y + (17 if i == 7 else 11)),
                         fill=A + (220 if i == 7 else 130,), outline=P + (190,), width=2)
        for rr in (166, 132):
            draw.arc((cx - rr, cy - rr, cx + rr, cy + rr), 20, 310, fill=A + (120,), width=2)
        draw.text((cx - 79, cy + 178), "RESEARCH SIGNAL", font=small_font, fill=P + (170,))

    elif motif == "chip":
        # Compute and model layer.
        draw.rounded_rectangle((cx - 120, cy - 120, cx + 120, cy + 120), radius=16,
                               fill=A + (45,), outline=A + (235,), width=4)
        draw.rounded_rectangle((cx - 72, cy - 72, cx + 72, cy + 72), radius=8,
                               outline=P + (190,), width=2)
        for i in range(-3, 4):
            offset = i * 30
            draw.line((cx + offset, cy - 120, cx + offset, cy - 152), fill=P + (180,), width=4)
            draw.line((cx + offset, cy + 120, cx + offset, cy + 152), fill=P + (180,), width=4)
            draw.line((cx - 120, cy + offset, cx - 152, cy + offset), fill=P + (180,), width=4)
            draw.line((cx + 120, cy + offset, cx + 152, cy + offset), fill=P + (180,), width=4)
        draw.line((cx - 54, cy - 48, cx - 12, cy - 18, cx + 42, cy + 43), fill=A + (225,), width=5)
        draw.text((cx - 56, cy + 178), "COMPUTE", font=small_font, fill=P + (170,))

    else:
        # Abstract AI network fallback.
        nodes = [(cx + rng.randint(-150, 150), cy + rng.randint(-130, 120)) for _ in range(10)]
        for i, (x1, y1) in enumerate(nodes):
            for x2, y2 in nodes[i + 1:]:
                if abs(x1 - x2) + abs(y1 - y2) < 150:
                    draw.line((x1, y1, x2, y2), fill=A + (60,), width=1)
        for x, y in nodes:
            dot(x, y, rng.choice((3, 4, 5)), P, 180)
        draw.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=A + (230,))
        draw.text((cx - 55, cy + 178), "AI SIGNAL", font=small_font, fill=P + (170,))


def _fit_title(draw, title, max_width=690, max_lines=4):
    """Pick the largest serif size that fits every word of the headline."""
    words = (title or "").split()
    for size in (46, 42, 38, 34, 31, 28):
        font = _font("serif", size)
        lines = _wrap(draw, title, font, max_width, max_lines)
        used = sum(len(line.split()) for line in lines)
        if used >= len(words):
            return font, lines, size
    font = _font("serif", 27)
    lines = _wrap(draw, title, font, max_width, max_lines)
    if lines and len(" ".join(lines).split()) < len(words):
        lines[-1] = lines[-1].rstrip(" .") + "…"
    return font, lines, 27


def generate_editorial_cover(folder, title, topic="", source="", seed=None):
    """Create a 1200x675 owned illustration; return its filename.

    The image is deterministic for the same seed/title, so it can be
    regenerated without a model or a network call.
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1((seed or title or "nasser").encode("utf-8")).hexdigest()[:16]
    rng = random.Random(key)
    motif = _choose_motif(title)
    family = (PALETTE_FAMILIES.get(motif)
              or PALETTE_FAMILIES.get(topic or "")
              or PALETTE_FAMILIES["default"])
    palette = PALETTES[rng.choice(family)]
    ink, mid, accent, paper = palette
    width, height = 1200, 675
    image = Image.new("RGB", (width, height), ink)
    draw = ImageDraw.Draw(image, "RGBA")

    # Soft vertical field rather than a photographic background.
    for y in range(height):
        t = y / max(1, height - 1)
        draw.line([(0, y), (width, y)], fill=_mix(ink, mid, min(.72, t * .9)) + (255,))

    # The background follows the scene instead of repeating one template.
    cx, cy = int(width * .78), int(height * .45)
    ring_motifs = {"lock", "globe", "human", "chat"}
    if motif in ring_motifs:
        for radius, alpha in ((330, 24), (265, 32), (200, 44), (135, 54), (70, 70)):
            draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius),
                         outline=_mix(accent, paper, .12) + (alpha,), width=2)
        for i in range(7):
            x = 760 + i * 36
            draw.arc((x - 210, 88, x + 190, 590), 205, 335,
                     fill=_hex(accent) + (35 + i * 9,), width=2)
    elif motif == "media":
        for i in range(11):
            y = 180 + i * 38
            draw.line((690, y, 1160, y), fill=_mix(paper, mid, .35) + (34,), width=1)
        for i in range(18):
            x = 700 + i * 26
            draw.line((x, 430, x, 430 + (i % 4) * 12), fill=_hex(accent) + (55,), width=2)
    elif motif in {"city", "finance", "timeline"}:
        for x in range(680, 1180, 38):
            draw.line((x, 120, x, 580), fill=_mix(paper, mid, .45) + (22,), width=1)
        for y in range(150, 600, 38):
            draw.line((680, y, 1180, y), fill=_mix(paper, mid, .45) + (22,), width=1)
    else:
        for i in range(15):
            x = 680 + i * 38
            draw.line([(x, 90), (x + 150, 590)], fill=_mix(paper, mid, .4) + (16,), width=1)
        for row in range(6):
            for col in range(9):
                px, py = 720 + col * 42, 105 + row * 42
                draw.ellipse((px, py, px + 2, py + 2), fill=_hex(paper) + (55,))

    if motif == "network":
        # Only the neutral fallback keeps the diagonal ribbon.
        draw.polygon([(0, 560), (610, 350), (760, 410), (210, 675), (-80, 675)],
                     fill=_hex(accent) + (190,))
        draw.polygon([(0, 600), (610, 390), (680, 420), (370, 675), (-60, 675)],
                     fill=_hex(paper) + (30,))
    draw.rounded_rectangle((56, 50, 690, 140), radius=8,
                           fill=_hex(ink) + (120,), outline=_hex(paper) + (52,), width=1)

    # Typography: all house-owned.
    brand_font = _font("sans", 21)
    topic_font = _font("sans", 15)
    source_font = _font("regular", 16)
    small_font = _font("sans", 12)
    _draw_motif(draw, motif, 960, 328, accent, paper, mid, rng, small_font)
    draw.text((78, 72), "NASSER AI NEWS", font=brand_font, fill=_hex(paper) + (235,))
    label = TOPIC_LABELS.get(topic or "", "THE BRIEF")
    draw.text((78, 104), f"{label}  /  EDITORIAL ILLUSTRATION", font=topic_font,
              fill=_mix(paper, accent, .55) + (235,))
    draw.line((78, 150, 1120, 150), fill=_hex(paper) + (50,), width=1)

    title_font, title_lines, title_size = _fit_title(draw, title, 690, 4)
    y = 215
    for line in title_lines:
        draw.text((78, y), line, font=title_font, fill=_hex(paper) + (246,))
        y += title_size + 11
    draw.line((78, 510, 430, 510), fill=_hex(accent) + (220,), width=4)
    if source:
        draw.text((78, 548), f"Based on reporting by {source}", font=source_font,
                  fill=_mix(paper, mid, .25) + (220,))
    draw.text((78, 608), "ORIGINAL COVER  /  NASSER AI NEWS", font=small_font,
              fill=_hex(paper) + (150,))
    draw.text((940, 608), key[:8].upper(), font=small_font,
              fill=_hex(paper) + (105,))

    # A restrained grain layer keeps the flat colour from looking mechanical.
    noise = Image.effect_noise((width, height), 14).convert("L")
    grain = Image.merge("RGBA", (noise, noise, noise, Image.new("L", (width, height), 12)))
    image = Image.alpha_composite(image.convert("RGBA"), grain).convert("RGB")
    image = image.filter(ImageFilter.GaussianBlur(0.25))

    filename = f"cover_{key}.jpg"
    image.save(folder / filename, "JPEG", quality=88, optimize=True, progressive=True)
    return filename
