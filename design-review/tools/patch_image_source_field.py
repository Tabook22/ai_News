from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")
old = '''    image_credit = db.Column(db.String(300), default='')
    image_license = db.Column(db.String(40), default='')
    image_is_original = db.Column(db.Boolean, default=False)'''
new = '''    image_credit = db.Column(db.String(300), default='')
    image_license = db.Column(db.String(40), default='')
    image_source_url = db.Column(db.String(500), default='')
    image_is_original = db.Column(db.Boolean, default=False)'''
if "image_source_url = db.Column" not in s:
    s = s.replace(old, new, 1)
    print("image source field added")

old = '''            "image_credit": self.image_credit or "",
            "image_license": self.image_license or "",
            "image_is_original": bool(self.image_is_original),'''
new = '''            "image_credit": self.image_credit or "",
            "image_license": self.image_license or "",
            "image_source_url": self.image_source_url or "",
            "image_is_original": bool(self.image_is_original),'''
if '"image_source_url": self.image_source_url' not in s:
    s = s.replace(old, new, 1)
    print("image source dict added")

old = '''            'image_credit': "VARCHAR(300) DEFAULT ''",
            'image_license': "VARCHAR(40) DEFAULT ''",
            'image_is_original': "BOOLEAN DEFAULT 0",'''
new = '''            'image_credit': "VARCHAR(300) DEFAULT ''",
            'image_license': "VARCHAR(40) DEFAULT ''",
            'image_source_url': "VARCHAR(500) DEFAULT ''",
            'image_is_original': "BOOLEAN DEFAULT 0",'''
if "'image_source_url':" not in s:
    s = s.replace(old, new, 1)
    print("image source migration added")
p.write_text(s, encoding="utf-8")
