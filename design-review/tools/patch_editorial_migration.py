from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")
func = '''

def _ensure_editorial_fields():
    """Add originality/attribution columns and preserve existing source data."""
    try:
        inspector = db.inspect(db.engine)
        if 'news_items' not in inspector.get_table_names():
            return
        columns = [c['name'] for c in inspector.get_columns('news_items')]
        additions = {
            'source_title': "VARCHAR(500) DEFAULT ''",
            'source_image': "VARCHAR(500) DEFAULT ''",
            'image_credit': "VARCHAR(300) DEFAULT ''",
            'image_license': "VARCHAR(40) DEFAULT ''",
            'image_is_original': "BOOLEAN DEFAULT 0",
        }
        with db.engine.connect() as conn:
            for name, definition in additions.items():
                if name not in columns:
                    print(f"⚠️  news_items.{name} missing. Adding...")
                    conn.execute(db.text(f"ALTER TABLE news_items ADD COLUMN {name} {definition}"))
            conn.commit()
        # Existing stories keep their source title/image in the record. They are
        # not rewritten automatically; only new imports get editorial artwork.
        with db.engine.connect() as conn:
            conn.execute(db.text(
                "UPDATE news_items SET source_title = title "
                "WHERE (source_title IS NULL OR source_title = '') AND title IS NOT NULL"
            ))
            conn.execute(db.text(
                "UPDATE news_items SET source_image = image "
                "WHERE (source_image IS NULL OR source_image = '') AND image IS NOT NULL AND image != ''"
            ))
            conn.execute(db.text(
                "UPDATE news_items SET image_license = 'source' "
                "WHERE image_license IS NULL OR image_license = ''"
            ))
            conn.commit()
        print("✅ Editorial originality fields checked/completed.")
    except Exception as exc:
        print(f"⚠️ Editorial fields migration warning: {exc}")


'''
anchor = "# Initialize DB (Safe)"
if "_ensure_editorial_fields" not in s:
    s = s.replace(anchor, func + anchor, 1)
    s = s.replace("        _ensure_event_galleries()", "        _ensure_event_galleries()\n        _ensure_editorial_fields()", 1)
    print("editorial migration added")
p.write_text(s, encoding="utf-8")
