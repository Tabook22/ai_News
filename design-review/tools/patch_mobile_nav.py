from pathlib import Path

p = Path("app/templates/public_v3.html")
s = p.read_text(encoding="utf-8")

# Compact mobile subscribe action in the top bar
old = '''                <a class="btn btn-primary" href="{{ url_for('subscribe') }}">{{ 'Subscribe' if lang_pref != 'ar' else 'اشترك' }}</a>'''
if 'class="mobile-sub"' not in s:
    if old not in s:
        # Use the existing bilingual expression exactly as written.
        old = '''                <a class="btn btn-primary" href="{{ url_for('subscribe') }}">{{ 'اشترك' if lang_pref == 'ar' else 'Subscribe' }}</a>'''
    new = old + '''
                <a class="mobile-sub" href="{{ url_for('subscribe') }}"
                    aria-label="{{ 'النشرة الأسبوعية' if lang_pref == 'ar' else 'Weekly newsletter' }}">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true">
                        <rect x="3" y="5" width="18" height="14" rx="2"></rect>
                        <path d="m3.5 7 8.5 6 8.5-6"></path>
                    </svg>
                </a>'''
    s = s.replace(old, new, 1)
    print("mobile subscribe added")

# Replace the seven-item mobile tab bar with five clear destinations.
start = s.find('    <nav class="tabbar"')
end = s.find('    </nav>', start)
if start == -1 or end == -1:
    raise SystemExit("TABBAR NOT FOUND")

new_tabbar = '''    <nav class="tabbar" aria-label="{{ 'تنقل سريع' if lang_pref == 'ar' else 'Quick navigation' }}">
        <a href="{{ url_for('magazine_view') }}"
            {% if request.endpoint in ['home', 'magazine_view', 'newsroom'] %}aria-current="page"{% endif %}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                <path d="M4 5h16v14H4z"></path><path d="M8 9h8M8 13h5"></path>
            </svg>
            <span>{{ 'العدد' if lang_pref == 'ar' else 'Issue' }}</span>
        </a>
        <a href="{{ url_for('campus_weekly') }}">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                <path d="M3 10 12 4l9 6"></path><path d="M5 10v9h14v-9"></path>
            </svg>
            <span>{{ 'القسم' if lang_pref == 'ar' else 'Department' }}</span>
        </a>
        <a href="{{ url_for('learn_page') }}"
            {% if request.endpoint in ['learn_page', 'glossary_page'] %}aria-current="page"{% endif %}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                <path d="M12 3 2 8l10 5 10-5z"></path><path d="M6 10.5V16c0 1.5 2.7 3 6 3s6-1.5 6-3v-5.5"></path>
            </svg>
            <span>{{ 'تعلّم' if lang_pref == 'ar' else 'Learn' }}</span>
        </a>
        <a href="{{ url_for('find_stories') }}?focus=search">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                <circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path>
            </svg>
            <span>{{ 'بحث' if lang_pref == 'ar' else 'Search' }}</span>
        </a>
        {% set more_active = request.endpoint in ['watch_page', 'tools_directory', 'reference_library', 'ai_atlas', 'student_board', 'author_info', 'question_of_day', 'events_page'] %}
        <button type="button" class="tab-more {{ 'active' if more_active else '' }}"
            data-mobile-more-open aria-expanded="false" aria-controls="mobile-more-sheet">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                <circle cx="5" cy="12" r="1"></circle><circle cx="12" cy="12" r="1"></circle><circle cx="19" cy="12" r="1"></circle>
            </svg>
            <span>{{ 'المزيد' if lang_pref == 'ar' else 'More' }}</span>
        </button>
    </nav>

    <div class="mobile-more" id="mobile-more-sheet" hidden>
        <div class="mobile-more-backdrop" data-mobile-more-close></div>
        <section class="mobile-more-panel" role="dialog" aria-modal="true"
            aria-labelledby="mobile-more-title">
            <header class="mobile-more-head">
                <div>
                    <span class="eyebrow">{{ 'استكشف' if lang_pref == 'ar' else 'Explore' }}</span>
                    <h2 id="mobile-more-title">{{ 'المزيد من المجلة' if lang_pref == 'ar' else 'More from the magazine' }}</h2>
                </div>
                <button type="button" class="mobile-more-close" data-mobile-more-close
                    aria-label="{{ 'إغلاق' if lang_pref == 'ar' else 'Close' }}">&times;</button>
            </header>
            <div class="mobile-more-grid">
                <a href="{{ url_for('watch_page') }}"><b>{{ 'مشاهدة' if lang_pref == 'ar' else 'Watch' }}</b><span>{{ 'فيديوهات مختارة' if lang_pref == 'ar' else 'Curated AI videos' }}</span></a>
                <a href="{{ url_for('tools_directory') }}"><b>{{ 'أدوات' if lang_pref == 'ar' else 'Tools' }}</b><span>{{ 'دليل أدوات الذكاء الاصطناعي' if lang_pref == 'ar' else 'The AI tools directory' }}</span></a>
                <a href="{{ url_for('reference_library') }}"><b>{{ 'المكتبة' if lang_pref == 'ar' else 'Library' }}</b><span>{{ 'كتب وأبحاث ومقررات' if lang_pref == 'ar' else 'Books, papers, courses' }}</span></a>
                <a href="{{ url_for('ai_atlas') }}"><b>{{ 'أطلس الذكاء الاصطناعي' if lang_pref == 'ar' else 'AI Atlas' }}</b><span>{{ 'منشورات ومختبرات ومراكز' if lang_pref == 'ar' else 'Publications, labs and hubs' }}</span></a>
                <a href="{{ url_for('question_of_day') }}"><b>{{ 'سؤال اليوم' if lang_pref == 'ar' else 'Question of the day' }}</b><span>{{ 'اقرأ، فكّر، وأجب' if lang_pref == 'ar' else 'Read, think, answer' }}</span></a>
                <a href="{{ url_for('events_page') }}"><b>{{ 'لحظات وطنية' if lang_pref == 'ar' else 'National moments' }}</b><span>{{ 'مناسبات القسم والوطن' if lang_pref == 'ar' else 'National and campus occasions' }}</span></a>
                <a href="{{ url_for('student_board') }}"><b>{{ 'لوحة الطلبة' if lang_pref == 'ar' else 'Student board' }}</b><span>{{ 'أسئلة وأفكار وروابط' if lang_pref == 'ar' else 'Questions, ideas and links' }}</span></a>
                <a href="{{ url_for('author_info') }}"><b>{{ 'المؤلف' if lang_pref == 'ar' else 'Author' }}</b><span>{{ 'عن محرر المجلة' if lang_pref == 'ar' else 'About the editor' }}</span></a>
            </div>
            <a class="mobile-more-subscribe" href="{{ url_for('subscribe') }}">
                {{ 'اشترك في نشرة الأحد' if lang_pref == 'ar' else 'Get the Sunday brief' }}
                <span aria-hidden="true">→</span>
            </a>
        </section>
    </div>
'''
s = s[:start] + new_tabbar + s[end + len('    </nav>\n'):]
p.write_text(s, encoding="utf-8")
print("mobile tab bar replaced")
