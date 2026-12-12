"""Free-licensed photo covers from Openverse.

Openverse aggregates CC0, public-domain and Creative Commons BY images from
Wikimedia, Flickr, Rawpixel and other sources. Only licences that allow
commercial reuse and adaptation without a share-alike obligation are used.
Every saved photo keeps its creator, licence and source URL for attribution.
"""
from __future__ import annotations

import hashlib
import io
import os
import re
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

from editorial_art import _fit_title, _font, _hex


OPENVERSE = "https://api.openverse.org/v1/images/"
USER_AGENT = "NasserAInews/1.0 (student magazine; image attribution preserved)"

QUERY_MAP = {
    "city": ["London protest", "city street"],
    "policy": ["London protest", "government building"],
    "research": ["chemistry laboratory", "laboratory"],
    "health": ["medical laboratory", "hospital"],
    "climate": ["data center", "power lines", "wind turbines"],
    "security": ["cybersecurity computer", "server room"],
    "media": ["AI conference", "microphone studio"],
    "finance": ["stock market", "financial district"],
    "robot": ["robot", "robotics laboratory"],
    "default": ["artificial intelligence technology", "technology computer"],
}
BANNED_TITLE = ("poster", "logo", "map", "chart", "graph", "diagram", "screenshot",
                "book cover", "infographic", "flyer", "sign")


def _clean(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _candidate_ok(item, query=""):
    try:
        width = int(item.get("width") or 0)
        height = int(item.get("height") or 0)
    except (TypeError, ValueError):
        return None
    title = _clean(item.get("title")).lower()
    url = item.get("url") or ""
    provider = _clean(item.get("source")).lower()
    if width < 900 or height < 500 or width < height * 1.15:
        return None
    if not url.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png")):
        return None
    if any(word in title for word in BANNED_TITLE):
        return None
    if provider in ("rawpixel", "wellcome_collection"):
        return None
    if not item.get("license") or item.get("license") not in ("cc0", "pdm", "by"):
        return None
    # Require the image title/tags to mention the thing being searched for.
    stop = {"photo", "image", "the", "and", "with", "from", "that", "this", "for", "into", "about"}
    terms = [word for word in re.findall(r"[a-z0-9]+", query.lower()) if len(word) > 2 and word not in stop]
    tags = item.get("tags") or []
    if isinstance(tags, list):
        tag_text = " ".join(
            (tag.get("name", "") if isinstance(tag, dict) else str(tag)) for tag in tags
        )
    else:
        tag_text = str(tags)
    haystack = title
    if terms and not any(term in haystack for term in terms):
        return None
    return item


def find_free_photo(title, topic):
    """Return a downloadable, attributable landscape photo or None."""
    text = (title or "").lower()
    if "london" in text:
        queries = ["London protest"]
    elif "power grid" in text or "data center" in text or "data centre" in text:
        queries = ["data center", "power lines"]
    elif "scientist" in text or "laboratory" in text:
        queries = ["chemistry laboratory", "laboratory"]
    elif "conference" in text:
        queries = ["AI conference"]
    elif "stock" in text or "invest" in text:
        queries = ["stock market"]
    else:
        queries = QUERY_MAP.get(topic or "default", QUERY_MAP["default"])

    for query in queries:
        try:
            response = requests.get(
                OPENVERSE,
                params={
                    "q": query,
                    "license": "cc0,pdm,by",
                    "license_type": "commercial",
                    "page_size": 20,
                    "mature": "false",
                },
                headers={"User-Agent": USER_AGENT},
                timeout=20,
            )
            if response.status_code != 200:
                continue
            for item in response.json().get("results", []):
                candidate = _candidate_ok(item, query)
                if not candidate:
                    continue
                try:
                    raw = requests.get(candidate["url"], headers={"User-Agent": USER_AGENT}, timeout=25)
                    raw.raise_for_status()
                    image = ImageOps.exif_transpose(Image.open(io.BytesIO(raw.content))).convert("RGB")
                    if image.width < 900 or image.height < 500:
                        continue
                    return candidate, image
                except Exception:
                    continue
        except requests.RequestException:
            continue
    return None, None


def _cover(image, title, topic, source, credit, seed):
    """Crop a free photo into a branded, readable 1200x675 cover."""
    width, height = 1200, 675
    ratio = width / height
    src_ratio = image.width / max(1, image.height)
    if src_ratio > ratio:
        new_w = int(image.height * ratio)
        left = (image.width - new_w) // 2
        image = image.crop((left, 0, left + new_w, image.height))
    else:
        new_h = int(image.width / ratio)
        top = (image.height - new_h) // 2
        image = image.crop((0, top, image.width, top + new_h))
    image = image.resize((width, height), Image.LANCZOS)
    image = ImageEnhance.Color(image).enhance(0.88)

    # Dark left-hand field for editorial type.
    overlay = Image.new("RGBA", (width, height), (4, 10, 15, 0))
    od = ImageDraw.Draw(overlay)
    for x in range(0, 780):
        alpha = int(205 * max(0, 1 - x / 780))
        od.rectangle((x, 0, x + 1, height), fill=(4, 10, 15, alpha))
    od.rectangle((0, height - 78, width, height), fill=(4, 10, 15, 185))
    image = Image.alpha_composite(image.convert("RGBA"), overlay)

    draw = ImageDraw.Draw(image, "RGBA")
    paper = (247, 241, 227)
    accent = (239, 179, 94)
    brand_font = _font("sans", 21)
    topic_font = _font("sans", 14)
    small_font = _font("sans", 12)
    source_font = _font("regular", 15)
    draw.text((56, 78), "NASSER AI NEWS", font=brand_font, fill=paper + (245,))
    draw.text((56, 110), f"{topic.upper() or 'THE BRIEF'}  /  FREE-LICENSED PHOTO",
              font=topic_font, fill=accent + (235,))
    draw.line((56, 142, 560, 142), fill=paper + (70,), width=1)

    title_font, lines, size = _fit_title(draw, title, 690, 4)
    y = 176
    for line in lines:
        draw.text((56, y), line, font=title_font, fill=paper + (248,))
        y += size + 11
    draw.line((56, 526, 270, 526), fill=accent + (230,), width=4)
    if source:
        draw.text((56, 550), f"Based on reporting by {source}", font=source_font, fill=paper + (190,))
    draw.text((56, 618), credit[:116], font=small_font, fill=paper + (170,))
    key = hashlib.sha1((seed or title or "photo").encode("utf-8")).hexdigest()[:16]
    draw.text((1040, 618), key[:8].upper(), font=small_font, fill=paper + (100,))
    return image.convert("RGB"), key


def make_free_photo_cover(folder, title, topic="", source="", seed=None):
    """Search Openverse and return (url_path, metadata) or None."""
    candidate, image = find_free_photo(title, topic)
    if not candidate or image is None:
        return None
    creator = _clean(candidate.get("creator")) or "Unknown photographer"
    provider = _clean(candidate.get("source")) or "Openverse"
    licence = _clean(candidate.get("license")).upper()
    version = _clean(candidate.get("license_version"))
    licence_label = f"{licence} {version}".strip()
    credit = f"Photo: {creator} / {provider} ({licence_label}; cropped)"
    cover, key = _cover(image, title, topic, source, credit,
                        seed or (title or "") + "|free-photo-v1")
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    filename = f"photo_{key}.jpg"
    cover.save(out / filename, "JPEG", quality=88, optimize=True, progressive=True)
    return {
        "path": f"/static/uploads/images/generated/{filename}",
        "credit": credit,
        "license": f"cc-{licence.lower()}-{version}".strip("-"),
        "source_url": candidate.get("foreign_landing_url") or candidate.get("url") or "",
        "creator": creator,
        "provider": provider,
    }
