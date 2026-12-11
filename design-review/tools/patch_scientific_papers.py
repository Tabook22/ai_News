from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")

model = '''

class ScientificPaper(db.Model):
    """A curated AI paper, explained for beginners."""
    __tablename__ = 'scientific_papers'
    id = db.Column(db.Integer, primary_key=True)
    title_en = db.Column(db.String(400), nullable=False)
    title_ar = db.Column(db.String(400), default='')
    authors = db.Column(db.String(400), default='')
    venue = db.Column(db.String(240), default='')
    year = db.Column(db.Integer)
    paper_url = db.Column(db.Text, default='')
    doi = db.Column(db.String(200), default='')
    topic = db.Column(db.String(80), default='')
    summary_en = db.Column(db.Text, default='')
    summary_ar = db.Column(db.Text, default='')
    method_en = db.Column(db.Text, default='')
    method_ar = db.Column(db.Text, default='')
    findings_en = db.Column(db.Text, default='')
    findings_ar = db.Column(db.Text, default='')
    impact_en = db.Column(db.Text, default='')
    impact_ar = db.Column(db.Text, default='')
    beginner_en = db.Column(db.Text, default='')
    beginner_ar = db.Column(db.Text, default='')
    limits_en = db.Column(db.Text, default='')
    limits_ar = db.Column(db.Text, default='')
    terms_json = db.Column(db.Text, default='[]')
    is_published = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    display_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title_en': self.title_en or '',
            'title_ar': self.title_ar or '',
            'authors': self.authors or '',
            'venue': self.venue or '',
            'year': self.year,
            'paper_url': self.paper_url or '',
            'doi': self.doi or '',
            'topic': self.topic or '',
            'summary_en': self.summary_en or '',
            'summary_ar': self.summary_ar or '',
            'method_en': self.method_en or '',
            'method_ar': self.method_ar or '',
            'findings_en': self.findings_en or '',
            'findings_ar': self.findings_ar or '',
            'impact_en': self.impact_en or '',
            'impact_ar': self.impact_ar or '',
            'beginner_en': self.beginner_en or '',
            'beginner_ar': self.beginner_ar or '',
            'limits_en': self.limits_en or '',
            'limits_ar': self.limits_ar or '',
            'terms_json': self.terms_json or '[]',
            'is_published': self.is_published if self.is_published is not None else True,
            'is_featured': bool(self.is_featured),
            'display_order': self.display_order or 0,
            'created_at': self.created_at.isoformat() if self.created_at else '',
        }

'''
anchor = "class EventGallery(db.Model):"
if "class ScientificPaper" not in s:
    s = s.replace(anchor, model + anchor, 1)
    print("paper model added")

# Admin routes: place before library admin routes.
routes = '''

@app.route('/papers')
def papers_page():
    ar = get_lang_pref() == 'ar'
    papers = (ScientificPaper.query
              .filter(ScientificPaper.is_published.isnot(False))
              .order_by(ScientificPaper.is_featured.desc(),
                        ScientificPaper.display_order.asc(),
                        ScientificPaper.created_at.desc())
              .all())
    featured = papers[0] if papers else None
    archive = papers[1:] if len(papers) > 1 else []
    return render_template('papers.html', paper=featured, papers=archive,
                           ar=ar, terms=_paper_terms(featured) if featured else [])


@app.route('/papers/<int:paper_id>')
def paper_detail(paper_id):
    ar = get_lang_pref() == 'ar'
    paper = ScientificPaper.query.get_or_404(paper_id)
    if not paper.is_published:
        abort(404)
    return render_template('papers.html', paper=paper, papers=[], ar=ar,
                           terms=_paper_terms(paper))


@app.route('/desk/papers')
@login_required
def papers_admin():
    papers = (ScientificPaper.query
              .order_by(ScientificPaper.is_featured.desc(),
                        ScientificPaper.display_order.asc(),
                        ScientificPaper.created_at.desc())
              .all())
    return render_template('papers_admin.html', papers=papers)


@app.route('/desk/papers/new', methods=['GET', 'POST'])
@login_required
def add_paper():
    if request.method == 'POST':
        paper, error = _save_paper_from_form(None)
        if error:
            flash(error, 'error')
            return render_template('paper_form.html', paper=None, form=request.form)
        flash('Scientific paper added.', 'success')
        return redirect(url_for('papers_admin'))
    return render_template('paper_form.html', paper=None, form={})


@app.route('/desk/papers/<int:paper_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_paper(paper_id):
    paper = ScientificPaper.query.get_or_404(paper_id)
    if request.method == 'POST':
        paper, error = _save_paper_from_form(paper)
        if error:
            flash(error, 'error')
            return render_template('paper_form.html', paper=paper, form=request.form)
        flash('Scientific paper updated.', 'success')
        return redirect(url_for('papers_admin'))
    return render_template('paper_form.html', paper=paper, form={})


@app.route('/desk/papers/<int:paper_id>/delete', methods=['POST'])
@login_required
def delete_paper(paper_id):
    paper = ScientificPaper.query.get_or_404(paper_id)
    db.session.delete(paper)
    db.session.commit()
    flash('Scientific paper deleted.', 'success')
    return redirect(url_for('papers_admin'))


def _paper_terms(paper):
    if not paper:
        return []
    try:
        raw = json.loads(paper.terms_json or '[]')
    except (TypeError, ValueError):
        return []
    result = []
    for item in raw if isinstance(raw, list) else []:
        if isinstance(item, dict) and item.get('term'):
            result.append({'term': str(item.get('term')), 'definition': str(item.get('definition') or '')})
    return result


def _paper_value(paper, field, form=None):
    if form is not None:
        return (form.get(field) or '').strip()
    return getattr(paper, field, '') or ''


def _save_paper_from_form(paper):
    form = request.form
    title_en = _paper_value(paper, 'title_en', form)
    if not title_en:
        return paper, 'An English paper title is required.'
    if paper is None:
        paper = ScientificPaper()
        db.session.add(paper)
    for field in ('title_en', 'title_ar', 'authors', 'venue', 'topic',
                  'summary_en', 'summary_ar', 'method_en', 'method_ar',
                  'findings_en', 'findings_ar', 'impact_en', 'impact_ar',
                  'beginner_en', 'beginner_ar', 'limits_en', 'limits_ar',
                  'paper_url', 'doi'):
        setattr(paper, field, _paper_value(paper, field, form))
    try:
        paper.year = int(form.get('year') or 0) or None
        paper.display_order = int(form.get('display_order') or 0)
    except ValueError:
        paper.year = None
        paper.display_order = 0
    paper.is_published = bool(form.get('is_published'))
    paper.is_featured = bool(form.get('is_featured'))
    terms = []
    for line in (form.get('terms') or '').splitlines():
        if '|' in line:
            term, definition = line.split('|', 1)
            if term.strip():
                terms.append({'term': term.strip(), 'definition': definition.strip()})
    paper.terms_json = json.dumps(terms, ensure_ascii=False)
    db.session.commit()
    return paper, None

'''
anchor2 = "@app.route('/desk/library')\n@login_required\ndef library_admin():"
if "def papers_page(" not in s:
    s = s.replace(anchor2, routes + anchor2, 1)
    print("paper routes added")

p.write_text(s, encoding="utf-8")
