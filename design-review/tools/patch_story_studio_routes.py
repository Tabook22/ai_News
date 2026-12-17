from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")

studio = '''

def _studio_story_status(story):
    source = (story.get("source_title") or "").strip()
    title = (story.get("title") or "").strip()
    needs_rewrite = bool(source and _title_key(source) == _title_key(title))
    return {
        "needs_rewrite": needs_rewrite,
        "has_title": bool(title),
        "has_image": bool(story.get("image")),
        "image_license": story.get("image_license") or "",
        "image_is_original": bool(story.get("image_is_original")),
        "has_source": bool(story.get("url")),
    }


@app.route('/desk/studio')
@login_required
def story_studio():
    settings = MagazineSettings.get_settings()
    stories = _v3_dedupe(_v3_story_rows())
    world = [story for story in stories if (story.get("wing") or "world") != "campus"]
    campus = [story for story in stories if (story.get("wing") or "") == "campus"]
    pin = (settings.cover_world_id or "").strip() if settings else ""
    lead = next((story for story in world if story["id"] == pin), None)
    if lead is None:
        lead = next((story for story in world if story.get("category") == "top"), None)
    if lead is None and world:
        lead = world[0]
    briefs = [story for story in world if not lead or story["id"] != lead["id"]][:4]
    paper = (ScientificPaper.query
             .filter(ScientificPaper.is_published.isnot(False))
             .order_by(ScientificPaper.is_featured.desc(),
                       ScientificPaper.display_order.asc(),
                       ScientificPaper.created_at.desc())
             .first())
    question = _today_question()
    active_events, _past_events = _public_events(limit=1)

    recent = []
    rows = (NewsItem.query.filter(NewsItem.is_published.isnot(False))
            .order_by(NewsItem.timestamp.desc()).limit(14).all())
    for row in rows:
        story = row.to_dict()
        assign_desk(story)
        story["studio"] = _studio_story_status(story)
        recent.append(story)

    rewrite_count = sum(1 for item in recent if item["studio"]["needs_rewrite"])
    missing_images = sum(1 for item in recent if not item["studio"]["has_image"])
    has_photo = sum(1 for item in world + campus
                    if (item.get("image_license") or "").startswith("cc-"))
    checks = [
        {"label": "Cover story ready", "ok": bool(lead), "detail": (lead.get("title") if lead else "Choose a cover story")},
        {"label": "Daily Signal ready", "ok": len(briefs) >= 3, "detail": f"{len(briefs)} brief stories"},
        {"label": "Paper of the moment", "ok": bool(paper), "detail": (paper.title_en if paper else "Choose a paper")},
        {"label": "Question of the Day", "ok": bool(question), "detail": ("Scheduled for today" if question else "Nothing scheduled for today")},
        {"label": "National moment", "ok": bool(active_events), "detail": (active_events[0].title_en if active_events else "No approved active event")},
        {"label": "Recent story images", "ok": missing_images == 0, "detail": f"{missing_images} missing / {has_photo} free-photo covers"},
    ]

    return render_template(
        'studio.html',
        lead=lead, briefs=briefs, paper=paper, question=question,
        active_event=active_events[0] if active_events else None,
        recent=recent, checks=checks, rewrite_count=rewrite_count,
        has_photo=has_photo, today=_gulf_today(),
    )


@app.route('/desk/studio/cover/<item_id>', methods=['POST'])
@login_required
def studio_set_cover(item_id):
    item = NewsItem.query.get_or_404(item_id)
    settings = MagazineSettings.get_settings()
    settings.cover_world_id = item.id
    db.session.commit()
    flash(f'Cover story set to: {item.title}', 'success')
    return redirect(url_for('story_studio'))


@app.route('/desk/studio/story/<item_id>/rewrite', methods=['POST'])
@login_required
def studio_rewrite_story(item_id):
    item = NewsItem.query.get_or_404(item_id)
    result = _draft_editorial_copy(item.title, item.summary or "", item.source or "")
    new_title = (result.get("title") or "").strip()
    if not new_title or _title_key(new_title) == _title_key(item.title or ""):
        flash('The AI provider did not return a new headline. Check the model key or edit the story manually.', 'error')
        return redirect(url_for('story_studio'))
    if not item.source_title:
        item.source_title = item.title
    item.title = new_title[:490]
    item.summary = result.get("summary") or item.summary
    if result.get("title_ar"):
        item.title_ar = result["title_ar"][:490]
    if result.get("summary_ar"):
        item.summary_ar = result["summary_ar"]
    db.session.commit()
    flash('Headline and summary refreshed.', 'success')
    return redirect(url_for('story_studio'))


@app.route('/desk/studio/story/<item_id>/cover', methods=['POST'])
@login_required
def studio_refresh_cover(item_id):
    item = NewsItem.query.get_or_404(item_id)
    topic = infer_topic(item.title or "", item.summary or "", item.source or "")
    cover = _cover_for_story(item.title or "", topic, item.source or "")
    if cover.get("path"):
        item.image = cover["path"]
        item.image_credit = cover["credit"]
        item.image_license = cover["license"]
        item.image_source_url = cover["source_url"]
        item.image_is_original = cover["is_original"]
        item.topic = topic
        db.session.commit()
        flash('Cover refreshed.', 'success')
    else:
        flash('No replacement cover was available.', 'error')
    return redirect(url_for('story_studio'))

'''
anchor = "@app.route('/newsroom')"
if "def story_studio(" not in s:
    s = s.replace(anchor, studio + anchor, 1)
    print("studio routes added")
p.write_text(s, encoding="utf-8")
