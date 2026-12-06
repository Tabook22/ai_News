from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")
old = '''    source = db.Column(db.String(200))
    url = db.Column(db.Text)
    image = db.Column(db.String(500))'''
new = '''    source = db.Column(db.String(200))
    url = db.Column(db.Text)
    image = db.Column(db.String(500))
    # Editorial originality and attribution. The original title/image stay on
    # record even when the magazine displays its own headline and artwork.
    source_title = db.Column(db.String(500), default='')
    source_image = db.Column(db.String(500), default='')
    image_credit = db.Column(db.String(300), default='')
    image_license = db.Column(db.String(40), default='')
    image_is_original = db.Column(db.Boolean, default=False)'''
assert old in s
s = s.replace(old, new, 1)

old = '''            "source": self.source,
            "url": self.url,
            "image": self.image,'''
new = '''            "source": self.source,
            "url": self.url,
            "image": self.image,
            "source_title": self.source_title or "",
            "source_image": self.source_image or "",
            "image_credit": self.image_credit or "",
            "image_license": self.image_license or "",
            "image_is_original": bool(self.image_is_original),'''
assert old in s
s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
print("model fields added")
