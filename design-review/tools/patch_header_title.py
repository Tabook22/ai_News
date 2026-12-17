from pathlib import Path

p = Path("app/templates/layout.html")
s = p.read_text(encoding="utf-8")
old = "'settings_page': A('settings')"
new = "'story_studio': 'Story Studio', 'studio_set_cover': 'Story Studio', 'studio_rewrite_story': 'Story Studio', 'studio_refresh_cover': 'Story Studio', 'settings_page': A('settings')"
if old in s and "'story_studio': 'Story Studio'" not in s:
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print("studio title added to head")
else:
    print("studio title already present or anchor missing")
