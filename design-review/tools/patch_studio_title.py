from pathlib import Path

p = Path("app/templates/layout.html")
s = p.read_text(encoding="utf-8")
old = "'admin_dashboard': t('Control room', 'غرفة التحكم'),"
new = "'admin_dashboard': t('Control room', 'غرفة التحكم'), 'story_studio': t('Story Studio', 'استوديو القصص'),"
if old in s and "'story_studio'" not in s:
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print("studio title added")
else:
    print("studio title anchor/state", old in s, "'story_studio'" in s)
