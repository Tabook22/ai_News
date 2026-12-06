from pathlib import Path

p = Path("agent/skills/content_processor/actions.py")
s = p.read_text(encoding="utf-8")

old = '''def process_news_item(title, snippet, url=None):
    """
    Takes raw news data and uses LLM to:
    1. Summarize/Polish English content
    2. Suggest a professional Arabic title
    3. Translate summary to Arabic
    """
    try:
        # Construct a rich prompt
        prompt = f"""
        You are an expert bilingual news editor for "Nasser AI News", a premium tech magazine.
        
        INPUT DATA:
        Title: {title}
        Context: {snippet}
        
        TASK:
        1. "summary_en": Write a 2-sentence executive summary in English. It must be engaging and professional.
        2. "title_ar": Write a professional, punchy Arabic headline for this news.
        3. "summary_ar": Write a 2-sentence Arabic summary. It must be in Modern Standard Arabic (Fusha), suitable for a tech magazine.
        
        OUTPUT FORMAT:
        Return ONLY valid JSON.
        {{
            "summary_en": "...",
            "title_ar": "...",
            "summary_ar": "..."
        }}
        """'''

new = '''def process_news_item(title, snippet, url=None):
    """
    Turn a source item into original Nasser AI News editorial copy.

    The source title is treated as a factual reference only. The returned
    English headline must be independently written, not a close paraphrase.
    The two summaries are factual and concise so readers still follow the
    original link for the full report.
    """
    try:
        prompt = f"""
        You are an editor for "Nasser AI News", a student AI magazine.
        You write original editorial copy, never a rewritten copy of another
        publication's headline or article.

        SOURCE HEADLINE (reference only): {title}
        SOURCE CONTEXT (facts only): {snippet}

        TASK:
        1. "title_en": Write a fresh, accurate English headline. Use a different
           sentence structure and wording from the source. Do not reuse distinctive
           phrases, word order, or the source's framing. Keep the verified entities
           and facts. Maximum 12 words. No clickbait, no quotation marks.
        2. "summary_en": Write exactly two factual sentences in plain English,
           in your own words. Do not copy or closely paraphrase source sentences.
        3. "title_ar": Write an independent Arabic headline, not a literal
           translation of the source or the English headline.
        4. "summary_ar": Write exactly two factual sentences in Modern Standard
           Arabic, in your own words.

        OUTPUT FORMAT:
        Return ONLY valid JSON.
        {{
            "title_en": "...",
            "summary_en": "...",
            "title_ar": "...",
            "summary_ar": "..."
        }}
        """'''
if old not in s:
    raise SystemExit("process_news_item prompt not found")
s = s.replace(old, new, 1)

s = s.replace('''        return {
            "title_ar": result.get("title_ar", ""),
            "summary_en": result.get("summary_en", ""),
            "summary_ar": result.get("summary_ar", "")
        }''', '''        return {
            "title_en": result.get("title_en", ""),
            "title_ar": result.get("title_ar", ""),
            "summary_en": result.get("summary_en", ""),
            "summary_ar": result.get("summary_ar", "")
        }''', 1)

s = s.replace('''    return {
        "title_ar": "",
        "summary_en": snippet, # Keep original
        "summary_ar": ""
    }''', '''    return {
        "title_en": "",
        "title_ar": "",
        "summary_en": snippet,  # Legacy fallback; caller decides whether to use it
        "summary_ar": ""
    }''', 1)

p.write_text(s, encoding="utf-8")
print("editorial processor updated")
