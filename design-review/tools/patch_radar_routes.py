from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")

helper = '''

RADAR_OPTIONS = (
    ("models", "Models & products", "النماذج والمنتجات", ("ai", "hardware", "robotics"), False),
    ("research", "Research & science", "الأبحاث والعلوم", ("science",), False),
    ("security", "Security & policy", "الأمن والسياسة", ("security", "business"), False),
    ("tools", "Coding & tools", "البرمجة والأدوات", ("software", "data"), False),
    ("campus", "Campus & events", "القسم والمناسبات", (), True),
)
RADAR_KEYS = {option[0]: option for option in RADAR_OPTIONS}


def radar_preferences():
    raw = request.cookies.get("ai_radar", "")
    chosen = []
    for key in raw.split(","):
        key = key.strip()
        if key in RADAR_KEYS and key not in chosen:
            chosen.append(key)
    return chosen


def _radar_match(story, selected):
    for key in selected:
        option = RADAR_KEYS.get(key)
        if not option:
            continue
        _, _en, _ar, desks, campus = option
        if campus and (story.get("wing") or "") == "campus":
            return True
        if story.get("desk") in desks and (story.get("wing") or "") != "campus":
            return True
    return False


@app.route('/radar', methods=['GET', 'POST'])
def radar_settings():
    if request.method == 'POST':
        chosen = [key for key in request.form.getlist('topics') if key in RADAR_KEYS]
        response = make_response(redirect(url_for('magazine_view')))
        if chosen:
            response.set_cookie('ai_radar', ','.join(chosen), max_age=31536000,
                                samesite='Lax', secure=request.is_secure)
        else:
            response.delete_cookie('ai_radar')
        return response
    return render_template('radar.html', options=RADAR_OPTIONS,
                           selected=radar_preferences(),
                           ar=get_lang_pref() == 'ar')

'''
anchor = "@app.route('/newsroom')"
if "def radar_settings(" not in s:
    s = s.replace(anchor, helper + anchor, 1)
    print("radar routes added")

p.write_text(s, encoding="utf-8")
