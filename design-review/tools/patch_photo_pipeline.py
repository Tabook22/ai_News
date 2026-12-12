from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")

helper = '''

def _cover_for_story(title, topic, source):
    """Prefer a relevant free-licensed photo for named real-world subjects.

    General AI stories keep the original house illustration. The photo search
    is deliberately limited to concrete subjects where a real photograph is
    likely to be more informative than an abstract motif.
    """
    text = (title or "").lower()
    triggers = ("london", "power grid", "data center", "data centre",
                "scientist", "laboratory", "conference", "stock market",
                "investing in", "city street")
    if any(trigger in text for trigger in triggers):
        try:
            from free_photos import make_free_photo_cover
            folder = os.path.join(app.config['UPLOAD_FOLDER'], 'images', 'generated')
            photo = make_free_photo_cover(
                folder, title, topic or "", source or "",
                seed=(title or "") + "|free-photo-v2",
            )
            if photo:
                return {
                    "path": photo["path"],
                    "credit": photo["credit"],
                    "license": photo["license"],
                    "source_url": photo["source_url"],
                    "is_original": False,
                }
        except Exception as exc:
            print(f"Free photo skipped: {exc}")
    path = _house_cover(title, topic, source)
    return {
        "path": path or "",
        "credit": "Nasser AI News editorial illustration" if path else "",
        "license": "generated" if path else "source",
        "source_url": "",
        "is_original": bool(path),
    }


'''
anchor = "def import_daily_top_stories(limit=5, force=False):"
if "def _cover_for_story(" not in s:
    s = s.replace(anchor, helper + anchor, 1)
    print("cover chooser added")

# First daily import block
old = '''        image = _house_cover(editorial["title"], topic, story.get("source") or "")
        _title, title_ar, summary_en, summary_ar, _body, _body_ar = ensure_bilingual_content('''
new = '''        cover = _cover_for_story(editorial["title"], topic, story.get("source") or "")
        image = cover["path"]
        _title, title_ar, summary_en, summary_ar, _body, _body_ar = ensure_bilingual_content('''
if old in s:
    s = s.replace(old, new, 1)
    print("daily cover chooser wired")
else:
    print("DAILY COVER BLOCK NOT FOUND")

# First item fields
old = '''            image_credit="Nasser AI News editorial illustration" if image else "",
            image_license="generated" if image else "source",
            image_is_original=bool(image),'''
new = '''            image_credit=cover["credit"],
            image_license=cover["license"],
            image_source_url=cover["source_url"],
            image_is_original=cover["is_original"],'''
if s.count(old) >= 1:
    s = s.replace(old, new, 1)
    print("daily image metadata wired")

# Second daily import block
old = '''    image = _house_cover(editorial["title"], topic, story.get("source") or "")
    _title, title_ar, summary_en, summary_ar, _body, _body_ar = ensure_bilingual_content('''
new = '''    cover = _cover_for_story(editorial["title"], topic, story.get("source") or "")
    image = cover["path"]
    _title, title_ar, summary_en, summary_ar, _body, _body_ar = ensure_bilingual_content('''
if old in s:
    s = s.replace(old, new, 1)
    print("brief cover chooser wired")

# Second item fields
old = '''        image_credit="Nasser AI News editorial illustration" if image else "",
        image_license="generated" if image else "source",
        image_is_original=bool(image),'''
new = '''        image_credit=cover["credit"],
        image_license=cover["license"],
        image_source_url=cover["source_url"],
        image_is_original=cover["is_original"],'''
if old in s:
    s = s.replace(old, new, 1)
    print("brief image metadata wired")

p.write_text(s, encoding="utf-8")
