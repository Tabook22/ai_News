"""Refresh existing house covers with the semantic illustration version."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "app"))

import app as magazine  # noqa: E402


def main():
    updated = 0
    with magazine.app.app_context():
        items = magazine.NewsItem.query.filter(
            magazine.NewsItem.image_license == "generated"
        ).all()
        for item in items:
            topic = magazine.infer_topic(item.title, item.summary or "", item.source or "")
            image = magazine._house_cover(item.title, topic, item.source or "")
            if image:
                item.image = image
                item.topic = topic
                updated += 1
                print(f"UPDATED: {item.title[:72]} -> {image}")
        magazine.db.session.commit()
    print(f"Semantic covers refreshed: {updated}")


if __name__ == "__main__":
    main()
