"""Try free-licensed photo covers for every current house-illustrated story.

Stories without a confident visual match keep their original semantic
illustration. Existing free-photo stories are left alone.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "app"))

import app as magazine  # noqa: E402
from free_photos import make_free_photo_cover  # noqa: E402


def main():
    changed = 0
    tried = 0
    with magazine.app.app_context():
        items = (magazine.NewsItem.query
                 .filter(magazine.NewsItem.is_published.isnot(False),
                         magazine.NewsItem.image_license == "generated")
                 .order_by(magazine.NewsItem.timestamp.desc())
                 .limit(30).all())
        for item in items:
            tried += 1
            topic = magazine.infer_topic(item.title or "", item.summary or "", item.source or "")
            folder = os.path.join(magazine.app.config['UPLOAD_FOLDER'], 'images', 'generated')
            try:
                result = make_free_photo_cover(
                    folder, item.title or "", topic, item.source or "",
                    seed=(item.id or item.title or "") + "|free-photo-v4",
                )
            except Exception as exc:
                print(f"SKIP (error): {(item.title or '')[:60]}: {exc}")
                continue
            if not result:
                continue
            item.image = result["path"]
            item.image_credit = result["credit"]
            item.image_license = result["license"]
            item.image_source_url = result["source_url"]
            item.image_is_original = False
            changed += 1
            print(f"PHOTO: {(item.title or '')[:70]} -> {result['path']}")
        magazine.db.session.commit()
    print(f"Tried {tried}; added {changed} free-photo covers.")


if __name__ == "__main__":
    main()
