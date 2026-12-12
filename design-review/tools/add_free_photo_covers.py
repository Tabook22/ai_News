"""Add free-licensed photo covers to a small curated set of current stories."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "app"))

import app as magazine  # noqa: E402
from free_photos import make_free_photo_cover  # noqa: E402


TARGETS = [
    "AI regulation takes to the streets of London",
    "Easing power grid congestion",
    "What does it mean to be a scientist in a world with AI?",
    "Briefing Chat: Live from the world’s biggest AI conference",
]


def main():
    updated = 0
    with magazine.app.app_context():
        for title in TARGETS:
            item = magazine.NewsItem.query.filter(
                magazine.NewsItem.title.like("%" + title[:52] + "%")
            ).first()
            if not item:
                print(f"SKIP (not found): {title}")
                continue
            topic = magazine.infer_topic(item.title, item.summary or "", item.source or "")
            folder = os.path.join(magazine.app.config['UPLOAD_FOLDER'], 'images', 'generated')
            try:
                result = make_free_photo_cover(
                    folder, item.title, topic, item.source or "",
                    seed=item.id + "|free-photo-v2",
                )
            except Exception as exc:
                print(f"SKIP (photo failed): {title}: {exc}")
                continue
            if not result:
                print(f"SKIP (no suitable photo): {title}")
                continue
            item.image = result["path"]
            item.image_credit = result["credit"]
            item.image_license = result["license"]
            item.image_source_url = result["source_url"]
            item.image_is_original = False
            updated += 1
            print(f"UPDATED: {item.title[:75]} -> {result['path']}")
        magazine.db.session.commit()
    print(f"Free-photo covers added: {updated}")


if __name__ == "__main__":
    main()
