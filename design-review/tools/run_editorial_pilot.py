"""Five-story editorial pilot.

Each item is rewritten as an independent Nasser AI News headline/summary and
given an owned house illustration. The original title, image URL and source
link are preserved for attribution and verification.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "app"))

import app as magazine  # noqa: E402


PILOT = [
    {
        "match": "OpenAI and Anthropic say their discovery",
        "title": "Two AI labs flag encryption risks after a joint security review",
        "title_ar": "مختبران للذكاء الاصطناعي يحذران من مخاطر التشفير بعد مراجعة أمنية مشتركة",
        "summary": "OpenAI and Anthropic say a joint security review uncovered weaknesses that led to a US encryption warning. The companies disclosed their findings to the National Security Agency.",
        "summary_ar": "قالت OpenAI وAnthropic إن مراجعة أمنية مشتركة كشفت نقاط ضعف أدت إلى تحذير أمريكي بشأن التشفير. وأبلغت الشركتان وكالة الأمن القومي بالنتائج.",
    },
    {
        "match": "A.I. Toys Remain Easy",
        "title": "Why AI toys are still slipping past marketplace safeguards",
        "title_ar": "لماذا لا تزال ألعاب الذكاء الاصطناعي تتجاوز ضوابط المتاجر؟",
        "summary": "Online marketplaces have removed some AI-enabled toys, but many remain easy to buy. The gap is renewing questions about how children interact with conversational products.",
        "summary_ar": "أزالت المتاجر الإلكترونية بعض ألعاب الذكاء الاصطناعي، لكن كثيرًا منها لا يزال متاحًا للشراء بسهولة. وتعيد هذه الفجوة طرح أسئلة حول تفاعل الأطفال مع المنتجات الحوارية.",
    },
    {
        "match": "YouTube is demonetizing AI music",
        "title": "YouTube draws a new line around AI-generated music royalties",
        "title_ar": "يوتيوب يرسم حدودًا جديدة لعائدات الموسيقى المولّدة بالذكاء الاصطناعي",
        "summary": "YouTube is restricting monetization for AI-generated music across its platforms. The move comes as artists and rights holders press for clearer rules on synthetic audio.",
        "summary_ar": "يقيّد يوتيوب تحقيق الدخل من الموسيقى المولّدة بالذكاء الاصطناعي عبر منصاته. ويأتي القرار وسط مطالبات الفنانين وأصحاب الحقوق بقواعد أوضح للصوت الاصطناعي.",
    },
    {
        "match": "Unified across the political spectrum",
        "title": "AI regulation takes to the streets of London",
        "title_ar": "تنظيم الذكاء الاصطناعي يخرج إلى شوارع لندن",
        "summary": "Campaigners marched in London to demand legislation shaped by the public rather than the industry. The demonstration shows how AI governance is becoming a mainstream political issue.",
        "summary_ar": "تظاهر نشطاء في لندن للمطالبة بتشريع يضعه الجمهور لا الصناعة. وتُظهر المسيرة تحوّل حوكمة الذكاء الاصطناعي إلى قضية سياسية عامة.",
    },
    {
        "match": "Introducing mid-conversation instructions",
        "title": "Gemini developers gain more control mid-conversation",
        "title_ar": "مطورو Gemini يحصلون على تحكم أكبر أثناء المحادثة",
        "summary": "Google is previewing instructions and tool changes that can be applied during a Gemini conversation. The update gives developers more control over multi-turn workflows.",
        "summary_ar": "تختبر جوجل تعليمات وتغييرات أدوات يمكن تطبيقها أثناء محادثة Gemini. ويمنح التحديث المطورين تحكمًا أكبر في سير العمل متعدد الأدوار.",
    },
]


def main():
    updated = 0
    with magazine.app.app_context():
        for entry in PILOT:
            item = magazine.NewsItem.query.filter(
                magazine.NewsItem.title.like("%" + entry["match"] + "%")
            ).first()
            if not item:
                print(f"SKIP (not found): {entry['match']}")
                continue
            if (item.image_license or "") == "generated":
                print(f"SKIP (already editorial): {item.title[:60]}")
                continue
            if not item.source_title:
                item.source_title = item.title or ""
            if not item.source_image:
                item.source_image = item.image or ""
            topic = magazine.infer_topic(entry["title"], entry["summary"], item.source or "")
            image = magazine._house_cover(entry["title"], topic, item.source or "")
            item.title = entry["title"][:490]
            item.title_ar = entry["title_ar"][:490]
            item.summary = entry["summary"]
            item.summary_ar = entry["summary_ar"]
            item.topic = topic
            item.image = image
            item.image_credit = "Nasser AI News editorial illustration"
            item.image_license = "generated"
            item.image_is_original = bool(image)
            updated += 1
            print(f"UPDATED: {item.title[:75]} -> {image}")
        magazine.db.session.commit()
    print(f"Pilot complete: {updated} stories updated.")


if __name__ == "__main__":
    main()
