from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")

old = '''def _question_for(day=None):
    """The published question for a date, or the latest past question."""
    today = day or _gulf_today()
    return (DailyQuestion.query
            .filter(DailyQuestion.is_published.isnot(False))
            .filter(DailyQuestion.question_date <= today)
            .order_by(DailyQuestion.question_date.desc(), DailyQuestion.id.desc())
            .first())'''
new = '''def _today_question():
    """Only the question explicitly scheduled for today."""
    return (DailyQuestion.query
            .filter(DailyQuestion.is_published.isnot(False),
                    DailyQuestion.question_date == _gulf_today())
            .order_by(DailyQuestion.id.desc())
            .first())


def _question_for_date(day):
    """An exact archived question, never a nearby date."""
    return (DailyQuestion.query
            .filter(DailyQuestion.is_published.isnot(False),
                    DailyQuestion.question_date == day)
            .order_by(DailyQuestion.id.desc())
            .first())'''
if old in s:
    s = s.replace(old, new, 1)
    print("question freshness helper replaced")
else:
    print("QUESTION HELPER MISSING")

s = s.replace(
    "question = _question_for(requested) if requested else _question_for()",
    "question = _question_for_date(requested) if requested else _today_question()",
    1,
)
s = s.replace("daily_question=_question_for(),", "daily_question=_today_question(),")
s = s.replace("daily_question=_question_for())", "daily_question=_today_question())")
p.write_text(s, encoding="utf-8")
print("question freshness patched")
