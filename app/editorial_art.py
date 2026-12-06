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


def generate_editorial_cover(folder, title, topic="", source="", seed=None):
    """Create a 1200x675 owned illustration; return its filename.

    The image is deterministic for the same seed/title, so it can be
    regenerated without a model or a network call.
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1((seed or title or "nasser").encode("utf-8")).hexdigest()[:16]
    rng = random.Random(key)
    palette = PALETTES.get(topic or "default", PALETTES["default"])
    ink, mid, accent, paper = palette
    width, height = 1200, 675
    image = Image.new("RGB", (width, height), ink)
    draw = ImageDraw.Draw(image, "RGBA")

    # Soft vertical field rather than a photographic background.
    for y in range(height):
        t = y / max(1, height - 1)
        draw.line([(0, y), (width, y)], fill=_mix(ink, mid, min(.72, t * .9)) + (255,))

    # Large, non-representational geometry: circles, arcs, and a signal grid.
    cx, cy = int(width * .78), int(height * .45)
    for radius, alpha in ((330, 24), (265, 32), (200, 44), (135, 54), (70, 70)):
        draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius),
                     outline=_mix(accent, paper, .12) + (alpha,), width=2)
    for i in range(7):
        x = 760 + i * 36
        draw.arc((x - 210, 88, x + 190, 590), 205, 335,
                 fill=_hex(accent) + (35 + i * 9,), width=2)
    for i in range(14):
        x = 650 + i * 42
        draw.line([(x, 0), (x + 190, height)], fill=_mix(paper, mid, .4) + (18,), width=1)
    for row in range(5):
        for col in range(9):
            px, py = 760 + col * 40, 100 + row * 40
            draw.ellipse((px, py, px + 3, py + 3), fill=_hex(paper) + (65,))
    # Bold diagonal ribbon, clipped by the canvas.
    draw.polygon([(0, 560), (610, 350), (760, 410), (210, 675), (-80, 675)],
                 fill=_hex(accent) + (190,))
    draw.polygon([(0, 600), (610, 390), (680, 420), (370, 675), (-60, 675)],
                 fill=_hex(paper) + (30,))
    draw.rounded_rectangle((56, 50, 690, 140), radius=8,
                           fill=_hex(ink) + (120,), outline=_hex(paper) + (52,), width=1)

    # Typography: all house-owned.
    brand_font = _font("sans", 21)
    topic_font = _font("sans", 15)
    title_font = _font("serif", 46)
    source_font = _font("regular", 16)
    small_font = _font("sans", 12)
    draw.text((78, 72), "NASSER AI NEWS", font=brand_font, fill=_hex(paper) + (235,))
    label = TOPIC_LABELS.get(topic or "", "THE BRIEF")
    draw.text((78, 104), f"{label}  /  EDITORIAL ILLUSTRATION", font=topic_font,
              fill=_mix(paper, accent, .55) + (235,))
    draw.line((78, 150, 1120, 150), fill=_hex(paper) + (50,), width=1)

    title_lines = _wrap(draw, title, title_font, 760, 3)
    y = 215
    for line in title_lines:
        draw.text((78, y), line, font=title_font, fill=_hex(paper) + (246,))
        y += 57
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
