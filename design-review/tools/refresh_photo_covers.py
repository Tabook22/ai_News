"""Refresh the top published stories with the newest title-specific photo search."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "app"))

import app as magazine  # noqa: E402
from free_photos import make_free_photo_cover  # noqa: E402


def main():
    changed = 0
    with magazine.app.app_context():
        items = (magazine.NewsItem.query
                 .filter(magazine.NewsItem.is_published.isnot(False))
                 .order_by(magazine.NewsItem.timestamp.desc())
                 .limit(35).all())
        for item in items:
            topic = magazine.infer_topic(item.title or "", item.summary or "", item.source or "")
            folder = os.path.join(magazine.app.config['UPLOAD_FOLDER'], 'images', 'generated')
            try:
                result = make_free_photo_cover(
                    folder, item.title or "", topic, item.source or "",
                    seed=(item.id or item.title or "") + "|photo-v6",
                )
            except Exception as exc:
                print(f"SKIP: {(item.title or '')[:55]}: {exc}")
                continue
            if not result:
                print(f"KEEP: {(item.title or '')[:55]}")
                continue
            item.image = result["path"]
            item.image_credit = result["credit"]
            item.image_license = result["license"]
            item.image_source_url = result["source_url"]
            item.image_is_original = False
            changed += 1
            print(f"PHOTO: {(item.title or '')[:65]} -> {result['path']}")
        magazine.db.session.commit()
    print(f"Refreshed photos: {changed}")


if __name__ == "__main__":
    main()
