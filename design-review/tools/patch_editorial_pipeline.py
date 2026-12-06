from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")

helper = '''

def _draft_editorial_copy(title, summary, source):
    """Draft original headline/summary; preserve the source when AI is off."""
    result = {}
    if content_processor and hasattr(content_processor, "process_news_item"):
        try:
            result = content_processor.process_news_item(
                title, summary or "", source or ""
            ) or {}
        except Exception as exc:
            print(f"Editorial copy skipped: {exc}")
    new_title = (result.get("title_en") or "").strip()
    new_summary = (result.get("summary_en") or "").strip()
    return {
        "title": (new_title or title or "")[:490],
        "summary": new_summary or summary or "",
        "title_ar": (result.get("title_ar") or "").strip(),
        "summary_ar": (result.get("summary_ar") or "").strip(),
    }


def _house_cover(title, topic, source):
    """Create an original 1200x675 illustration and return its public URL."""
    try:
        from editorial_art import generate_editorial_cover
        folder = os.path.join(app.config['UPLOAD_FOLDER'], 'images', 'generated')
        filename = generate_editorial_cover(folder, title or "The brief", topic or "", source or "")
        return f"/static/uploads/images/generated/{filename}"
    except Exception as exc:
        print(f"House cover skipped: {exc}")
        return ""


'''
anchor = "def import_daily_top_stories(limit=5, force=False):"
if "def _draft_editorial_copy(" not in s:
    s = s.replace(anchor, helper + anchor, 1)
    print("editorial helpers added")

# First daily-import block
old = '''        image = (story.get("image") or "")[:500]
        if not image and media_handler:
            try:
                image = (media_handler.get_image(story["url"]) or "")[:500]
            except Exception as exc:
                print(f"Daily brief image skipped: {exc}")
                image = ""

        _title, title_ar, summary_en, summary_ar, _body, _body_ar = ensure_bilingual_content(
            title_en=story["title"],
            summary_en=story["summary"],
            full_content_html=None,
        )'''
new = '''        source_title = story["title"]
        source_image = (story.get("image") or "")[:500]
        if not source_image and media_handler:
            try:
                source_image = (media_handler.get_image(story["url"]) or "")[:500]
            except Exception as exc:
                print(f"Daily brief image skipped: {exc}")
                source_image = ""

        editorial = _draft_editorial_copy(
            source_title, story.get("summary") or "", story.get("source") or ""
        )
        topic = infer_topic(editorial["title"], editorial["summary"], story.get("source") or "")
        image = _house_cover(editorial["title"], topic, story.get("source") or "")
        _title, title_ar, summary_en, summary_ar, _body, _body_ar = ensure_bilingual_content(
            title_en=editorial["title"],
            summary_en=editorial["summary"],
            full_content_html=None,
            title_ar=editorial["title_ar"] or None,
            summary_ar=editorial["summary_ar"] or None,
        )'''
if "source_title = story[\"title\"]" not in s:
    if old not in s:
        raise SystemExit("daily import block not found")
    s = s.replace(old, new, 1)
    print("daily import editorialized")

# First item fields
old = '''        item = NewsItem(
            title=story["title"][:490],
            title_ar=(title_ar or "")[:490],
            summary=summary_en,
            summary_ar=summary_ar,
            source=(story.get("source") or "World press")[:190],
            url=story["url"],
            image=image or "",
            category="second",
            article_type="external",
            is_published=True,
            on_issue=True,
            topic="",
            published_at=published_at,
            wing=classify_wing(story.get("source"), story["title"], summary_en),
        )'''
new = '''        item = NewsItem(
            title=editorial["title"][:490],
            title_ar=(title_ar or "")[:490],
            summary=summary_en,
            summary_ar=summary_ar,
            source=(story.get("source") or "World press")[:190],
            url=story["url"],
            image=image or "",
            source_title=source_title[:490],
            source_image=source_image,
            image_credit="Nasser AI News editorial illustration" if image else "",
            image_license="generated" if image else "source",
            image_is_original=bool(image),
            category="second",
            article_type="external",
            is_published=True,
            on_issue=True,
            topic=topic,
            published_at=published_at,
            wing=classify_wing(story.get("source"), editorial["title"], summary_en),
        )'''
if 'source_title=source_title[:490]' not in s:
    if old not in s:
        raise SystemExit("daily item block not found")
    s = s.replace(old, new, 1)
    print("daily item fields added")

# _store_brief_story block
old = '''    image = (story.get("image") or "")[:500]
    if not image and media_handler:
        try:
            image = (media_handler.get_image(story["url"]) or "")[:500]
        except Exception as exc:
            print(f"Daily brief image skipped: {exc}")
            image = ""
    _title, title_ar, summary_en, summary_ar, _body, _body_ar = ensure_bilingual_content(
        title_en=story["title"],
        summary_en=story["summary"],
        full_content_html=None,
    )'''
new = '''    source_title = story["title"]
    source_image = (story.get("image") or "")[:500]
    if not source_image and media_handler:
        try:
            source_image = (media_handler.get_image(story["url"]) or "")[:500]
        except Exception as exc:
            print(f"Daily brief image skipped: {exc}")
            source_image = ""
    editorial = _draft_editorial_copy(
        source_title, story.get("summary") or "", story.get("source") or ""
    )
    topic = infer_topic(editorial["title"], editorial["summary"], story.get("source") or "")
    image = _house_cover(editorial["title"], topic, story.get("source") or "")
    _title, title_ar, summary_en, summary_ar, _body, _body_ar = ensure_bilingual_content(
        title_en=editorial["title"],
        summary_en=editorial["summary"],
        full_content_html=None,
        title_ar=editorial["title_ar"] or None,
        summary_ar=editorial["summary_ar"] or None,
    )'''
if "source_title = story[\"title\"]\n    source_image" not in s:
    if old not in s:
        raise SystemExit("brief story block not found")
    s = s.replace(old, new, 1)
    print("brief story editorialized")

old = '''    item = NewsItem(
        title=story["title"][:490],
        title_ar=(title_ar or "")[:490],
        summary=summary_en,
        summary_ar=summary_ar,
        source=(story.get("source") or "World press")[:190],
        url=story["url"],
        image=image or "",
        category="second",
        article_type="external",
        is_published=True,
        topic="",
        published_at=published_at,
        wing=classify_wing(story.get("source"), story["title"], summary_en),
    )'''
new = '''    item = NewsItem(
        title=editorial["title"][:490],
        title_ar=(title_ar or "")[:490],
        summary=summary_en,
        summary_ar=summary_ar,
        source=(story.get("source") or "World press")[:190],
        url=story["url"],
        image=image or "",
        source_title=source_title[:490],
        source_image=source_image,
        image_credit="Nasser AI News editorial illustration" if image else "",
        image_license="generated" if image else "source",
        image_is_original=bool(image),
        category="second",
        article_type="external",
        is_published=True,
        topic=topic,
        published_at=published_at,
        wing=classify_wing(story.get("source"), editorial["title"], summary_en),
    )'''
if s.count("source_title=source_title[:490]") < 2:
    if old not in s:
        raise SystemExit("brief item block not found")
    s = s.replace(old, new, 1)
    print("brief item fields added")

p.write_text(s, encoding="utf-8")
