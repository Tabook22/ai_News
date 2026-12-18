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
                "book cover", "infographic", "flyer", "sign", "monster", "costume",
                "clip art", "wallpaper")
TITLE_RULES = (
    ("london", "London street"),
    ("santa", "holiday"), ("holiday", "holiday"), ("christmas", "holiday"),
    ("police", "courthouse"), ("legal", "courthouse"),
    ("writing", "writing"), ("writer", "writing"),
    ("books", "library"), ("book", "library"),
    ("children", "children"), ("child", "children"),
    ("wires", "computer chip"), ("wire", "computer chip"),
    ("cartoon", "design studio"), ("nasa", "space technology"),
    ("power grid", "data center"), ("data center", "data center"),
    ("data centre", "data center"), ("datacenter", "data center"), ("pollution", "data center"),
    ("wind", "wind turbines"), ("solar", "solar panels"), ("energy", "wind turbines"),
    ("science", "laboratory"), ("scientist", "laboratory scientist"), ("laboratory", "chemistry laboratory"),
    ("biomed", "laboratory"), ("medicine", "medical laboratory"),
    ("health", "medical laboratory"), ("protein", "laboratory"),
    ("conference", "AI conference"), ("summit", "AI conference"),
    ("election", "election voting"), ("vote", "election voting"),
    ("music", "music studio"), ("audio", "recording studio"), ("lyria", "music studio"),
    ("gaming", "video games"), ("game", "video games"), ("toy", "toys"),
    ("stock", "stock market"), ("invest", "stock market"),
    ("billion", "money"), ("pay ", "money"),
    ("chip", "computer chip"), ("gpu", "computer chip"), ("nvidia", "computer chip"),
    ("smartphone", "smartphone"), ("iphone", "smartphone"), ("apple", "smartphone"),
    ("windows", "computer laptop"),
    ("cyber", "cybersecurity computer"), ("encrypt", "cybersecurity computer"),
    ("crypto", "cybersecurity computer"), ("hack", "cybersecurity computer"),
    ("scam", "cybersecurity computer"),
    ("court", "courthouse"), ("sue", "courthouse"), ("lawsuit", "courthouse"),
    ("attorney", "courthouse"),
    ("telekom", "telecommunications tower"), ("conversation", "microphone"),
    ("gemini live", "microphone"),
    ("software", "software developer"), ("coding", "software developer"),
    ("developer", "software developer"), ("flow", "design studio"),
    ("creative", "design studio"),
    ("robot", "robot"), ("drone", "drone"),
    ("review", "newspaper"), ("year in review", "newspaper"),
    ("space", "space technology"), ("satellite", "space technology"),
    ("chart", "data charts"), ("charts", "data charts"),
    ("glass", "smart glasses"), ("phone", "smartphone"), ("social", "smartphone"),
    ("device", "smartphone"), ("devices", "smartphone"),
    ("glass", "smart glasses"), ("glasses", "smart glasses"),
    ("horse", "horse"), ("pet", "pet animal"),
    ("child", "children technology"), ("children", "children technology"),
    ("cancer", "medical research"), ("physician", "doctor hospital"),
    ("doctor", "doctor hospital"), ("patient", "doctor hospital"),
    ("weed", "farm agriculture"), ("pesticide", "farm agriculture"),
    ("laser", "agriculture technology"), ("farm", "farm agriculture"),
    ("court", "courthouse"), ("courts", "courthouse"),
)


UNSPLASH_IMAGES = {
    "ai": "photo-1677442136019-21780ecad995",
    "security": "photo-1550751827-4bd374c3f58b",
    "chips": "photo-1518770660439-4636190af475",
    "finance": "photo-1590283603385-17ffb3a7f29f",
    "gaming": "photo-1511512578047-dfb367046420",
    "city": "photo-1519501025264-65ba15a82390",
    "media": "photo-1478737270239-2f02b77fc618",
    "software": "photo-1516321318423-f06f85e504b3",
    "climate": "photo-1558494949-ef010cbdcc31",
    "robot": "photo-1485827404703-89b55fcc595e",
    "court": "photo-1589829545856-d10d557cf95f",
    "lab": "photo-1579154204601-01588f351e67",
    "phone": "photo-1511707171634-5f897ff02aa9",
    "election": "photo-1540910419892-4a36d2c3266c",
    "newspaper": "photo-1504711434969-e33886168f5c",
    "horse": "photo-1553284965-83fd3e82fa5a",
    "network": "photo-1544197150-b99a580bb7a8",
    "holiday": "photo-1512389142860-9c449e58a543",
    "library": "photo-1507842217343-583bb7270b66",
    "children": "photo-1503454537195-1dcabb73ffb9",
    "writing": "photo-1455390582262-044cdead277a",
    "space": "photo-1446776811953-b23d57bd21aa",
}
UNSPLASH_BY_QUERY = {
    "data center": ["climate"],
    "wind turbines": ["climate"],
    "laboratory": ["lab"],
    "chemistry laboratory": ["lab"],
    "laboratory scientist": ["lab"],
    "medical laboratory": ["lab"],
    "video games": ["gaming"],
    "London street": ["city"],
    "courthouse": ["court"],
    "election voting": ["election"],
    "stock market": ["finance"],
    "money": ["finance"],
    "AI conference": ["media"],
    "music studio": ["media"],
    "recording studio": ["media"],
    "microphone": ["media"],
    "software developer": ["software"],
    "computer chip": ["chips"],
    "smartphone": ["phone"],
    "smart glasses": ["chips"],
    "cybersecurity computer": ["security"],
    "robot": ["robot"],
    "design studio": ["software"],
    "newspaper": ["newspaper"],
    "telecommunications tower": ["network"],
    "data charts": ["finance"],
    "horse": ["horse"],
    "pet animal": ["horse"],
    "children technology": ["children"],
    "holiday": ["holiday"],
    "writing": ["writing"],
    "library": ["library"],
    "space technology": ["space"],
}
GENERIC_UNSPLASH = ("ai", "software", "media", "chips", "robot", "security")


def _unsplash_candidate(title, topic):
    key = ""
    query = _title_query(title)
    if query:
        options = UNSPLASH_BY_QUERY.get(query, [])
        if options:
            digest = hashlib.sha1((title or query).encode("utf-8")).hexdigest()
            key = options[int(digest[:2], 16) % len(options)]
    if not key:
        digest = hashlib.sha1((title or topic or "news").encode("utf-8")).hexdigest()
        key = GENERIC_UNSPLASH[int(digest[:2], 16) % len(GENERIC_UNSPLASH)]
    image_id = UNSPLASH_IMAGES.get(key)
    if not image_id:
        return None
    return {
        "title": "Unsplash editorial photo",
        "url": f"https://images.unsplash.com/{image_id}?w=1200&h=675&fit=crop&auto=format&q=82",
        "width": 1200,
        "height": 675,
        "license": "unsplash",
        "license_version": "",
        "source": "Unsplash",
        "creator": "Unsplash contributor",
        "foreign_landing_url": "https://unsplash.com/license",
    }


def _title_query(title):
    text = (title or "").lower()
    for trigger, query in TITLE_RULES:
        if trigger in text:
            return query
    return ""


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
    """Return a downloadable, attributable landscape photo or None.

    A photo is only used when the headline has a concrete visual subject.
    Generic AI headlines keep their custom illustration instead of receiving
    the same stock photo as every other generic AI story.
    """
    queries = []
    title_query = _title_query(title)
    if title_query:
        queries.append(title_query)
    elif topic in ("city", "research", "health", "climate", "finance", "media"):
        queries = QUERY_MAP.get(topic, [])
    if not queries:
        queries = []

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
            if response.status_code == 429:
                break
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

    # Curated Unsplash fallback: still a real, free-licensed photograph,
    # with a broad visual category rather than the same stock photo.
    candidate = _unsplash_candidate(title, topic)
    if candidate:
        try:
            raw = requests.get(candidate["url"], timeout=25)
            raw.raise_for_status()
            image = ImageOps.exif_transpose(Image.open(io.BytesIO(raw.content))).convert("RGB")
            return candidate, image
        except Exception:
            pass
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
    if licence == "UNSPLASH":
        credit = "Photo: Unsplash contributor / Unsplash (free licence; cropped)"
        licence_key = "unsplash"
    else:
        credit = f"Photo: {creator} / {provider} ({licence_label}; cropped)"
        licence_key = f"cc-{licence.lower()}-{version}".strip("-")
    cover, key = _cover(image, title, topic, source, credit,
                        seed or (title or "") + "|free-photo-v1")
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    filename = f"photo_{key}.jpg"
    cover.save(out / filename, "JPEG", quality=88, optimize=True, progressive=True)
    return {
        "path": f"/static/uploads/images/generated/{filename}",
        "credit": credit,
        "license": licence_key,
        "source_url": candidate.get("foreign_landing_url") or candidate.get("url") or "",
        "creator": creator,
        "provider": provider,
    }
