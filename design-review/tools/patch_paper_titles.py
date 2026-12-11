from pathlib import Path

p = Path("app/templates/layout.html")
s = p.read_text(encoding="utf-8")
old = "'events_admin': 'National moments', 'add_event': 'New event', 'edit_event': 'Edit event',"
new = ("'events_admin': 'National moments', 'add_event': 'New event', 'edit_event': 'Edit event', "
       "'papers_page': 'Scientific papers', 'paper_detail': 'Scientific paper', "
       "'papers_admin': 'Scientific papers', 'add_paper': 'New paper', 'edit_paper': 'Edit paper',")
if old in s and "'papers_page': 'Scientific papers'" not in s:
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print("paper titles added")
else:
    print("title anchor missing or already present")
