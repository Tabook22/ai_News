from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")

route = '''

@app.route('/magazine/article/<item_id>/classroom')
def article_classroom(item_id):
    """A printable classroom pack built from the published story and its source."""
    item = NewsItem.query.get_or_404(item_id)
    if item.is_published is False:
        abort(404)
    ar = get_lang_pref() == 'ar'
    story = item.to_dict()
    assign_desk(story)
    title = _v3_text(story, ar, 'title', 'title_ar')
    summary = _v3_text(story, ar, 'summary', 'summary_ar')
    why = _v3_text(story, ar, 'lesson_why', 'lesson_why_ar')
    ask = _v3_text(story, ar, 'lesson_ask', 'lesson_ask_ar')
    term = _v3_text(story, ar, 'lesson_term', 'lesson_term_ar')
    gloss = _v3_text(story, ar, 'lesson_gloss', 'lesson_gloss_ar')
    terms = glossary_hits(story, published_glossary())
    if term and all((t.get('en') or '').lower() != term.lower() for t in terms):
        terms = [{'en': term, 'ar_name': term, 'def_en': gloss, 'def_ar': gloss, 'cat': 'concept'}] + terms
    terms = terms[:4]
    first = _first_sentence(summary, 220) if summary else summary
    questions = []
    if ask:
        questions.append(ask)
    questions += [
        ('What is the central development in this report?' if not ar else 'ما التطور المركزي في هذا التقرير؟'),
        ('Which people, organisations or institutions are affected?' if not ar else 'ما الأشخاص أو المؤسسات المتأثرون؟'),
        ('What evidence or example would you check in the original report?' if not ar else 'ما الدليل أو المثال الذي ستتحقق منه في التقرير الأصلي؟'),
    ]
    quiz = [
        {
            'question': 'In one sentence, what is this story about?' if not ar else 'في جملة واحدة، عن ماذا تدور هذه القصة؟',
            'answer': first or summary,
        },
        {
            'question': 'What is the main claim or development?' if not ar else 'ما الادعاء أو التطور الرئيسي؟',
            'answer': first or summary,
        },
        {
            'question': 'Who is affected by it?' if not ar else 'من يتأثر بهذا التطور؟',
            'answer': 'Look for the named people, companies, institutions and groups in the report.' if not ar else 'ابحث عن الأشخاص والشركات والمؤسسات والجماعات المذكورة في التقرير.',
        },
        {
            'question': 'Why does the story matter beyond the headline?' if not ar else 'لماذا تهم القصة خارج العنوان؟',
            'answer': why or ('Use the classroom note and the original source to explain the wider impact.' if not ar else 'استخدم ملاحظة القاعة والمصدر الأصلي لشرح الأثر الأوسع.'),
        },
        {
            'question': 'What question would you ask the researcher or source?' if not ar else 'ما السؤال الذي ستطرحه على الباحث أو المصدر؟',
            'answer': 'A good answer asks about method, evidence, limitations or the people affected.' if not ar else 'الإجابة الجيدة تتعلق بالمنهج أو الأدلة أو القيود أو الأشخاص المتأثرين.',
        },
    ]
    activity = {
        'title': 'Three corners: is this change worth the risk?' if not ar else 'ثلاث زوايا: هل يستحق هذا التغيير المخاطرة؟',
        'steps': (
            ['Read the 60-second summary and underline one claim.', 'Stand in corner A (yes), B (not yet), or C (it depends).', 'Defend your corner in 60 seconds using one source detail.', 'The class writes a one-line verdict.']
            if not ar else
            ['اقرأ الملخص واُنْحُط على ادعاء واحد.', 'قف في الزاوية أ (نعم)، ب (ليس بعد)، أو ج (يعتمد).', 'دافع عن زاويتك في ٦٠ ثانية بدليل من المصدر.', 'تكتب القاعة حكمًا من سطر واحد.']
        ),
    }
    return render_template('classroom.html', item=story, title=title, summary=summary,
                           terms=terms, questions=questions, quiz=quiz, activity=activity,
                           why=why, ar=ar, source=item.source,
                           source_url=item.url, published=story.get('published_en'),
                           reading_minutes=story.get('reading_minutes') or 1)

'''
anchor = "@app.route('/find')"
if "def article_classroom(" not in s:
    s = s.replace(anchor, route + anchor, 1)
    print("classroom route added")
p.write_text(s, encoding="utf-8")
