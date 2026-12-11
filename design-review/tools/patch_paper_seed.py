from pathlib import Path

p = Path("app/app.py")
s = p.read_text(encoding="utf-8")

seed = '''

def seed_scientific_paper():
    """Seed the first paper journey when the library is empty."""
    try:
        if ScientificPaper.query.first():
            return
        terms = [
            {"term": "Large language model", "definition": "A neural network trained on huge amounts of text so it can predict and generate language."},
            {"term": "Reinforcement learning", "definition": "Training by reward and feedback rather than by copying a fixed correct answer."},
            {"term": "Chain of thought", "definition": "The intermediate reasoning steps a model writes before giving its final answer."},
            {"term": "Reward", "definition": "A score that tells the model whether its answer was correct or followed the requested format."},
            {"term": "GRPO", "definition": "Group Relative Policy Optimization: a reinforcement-learning method that compares answers within a group to estimate which ones are better."},
            {"term": "Distillation", "definition": "Training a smaller model to imitate the useful behaviour of a larger model."},
        ]
        paper = ScientificPaper(
            title_en="DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning",
            title_ar="DeepSeek-R1: تحفيز قدرة الاستدلال في النماذج اللغوية الكبيرة عبر التعلم المعزز",
            authors="DeepSeek-AI",
            venue="Nature 645, 633–638 (2025) · arXiv v2 (January 2026)",
            year=2025,
            paper_url="https://arxiv.org/abs/2501.12948",
            doi="10.1038/s41586-025-09422-z",
            topic="Reasoning",
            summary_en="DeepSeek-R1 asks whether a language model can learn to reason without being trained on human-written step-by-step solutions. Its answer: reinforcement learning with simple, checkable rewards can make reasoning behaviours emerge.",
            summary_ar="تسأل ورقة DeepSeek-R1 هل يمكن للنموذج اللغوي أن يتعلم الاستدلال دون التدريب على حلول خطوة بخطوة كتبها البشر. والإجابة أن التعلم المعزز بمكافآت بسيطة وقابلة للتحقق يمكن أن يُظهر سلوكيات الاستدلال.",
            method_en="The team began with a strong base model and let it generate its own reasoning traces. Instead of copying human demonstrations, they rewarded correct answers and the requested answer format on maths, coding and STEM problems. They first produced R1-Zero, then added a small cold-start stage and a multi-stage training recipe to create R1. They also distilled R1's reasoning into smaller models.",
            method_ar="بدأ الفريق بنموذج أساسي قوي وتركه يولّد مسارات استدلال خاصة به. فبدل نسخ حلول بشرية، كافأ النظام الإجابات الصحيحة والتنسيق المطلوب في مسائل الرياضيات والبرمجة والعلوم. أنتجوا أولًا R1-Zero، ثم أضافوا مرحلة بداية قصيرة ووصفة تدريب متعددة المراحل لإنتاج R1، كما نقلوا قدرات الاستدلال إلى نماذج أصغر.",
            findings_en="R1-Zero spontaneously began checking its work, revisiting mistakes and trying different strategies. R1 performed strongly on verifiable reasoning benchmarks, and the distilled models picked up much of the same reasoning behaviour at a smaller size. The paper's central result is that reasoning can be incentivised rather than demonstrated.",
            findings_ar="بدأ R1-Zero تلقائيًا بمراجعة عمله والعودة إلى الأخطاء وتجربة استراتيجيات مختلفة. وحقق R1 نتائج قوية في اختبارات الاستدلال القابلة للتحقق، واكتسبت النماذج المصغّرة كثيرًا من سلوك الاستدلال نفسه بحجم أصغر. والنتيجة المركزية للورقة هي أن الاستدلال يمكن تحفيزه بدل عرضه.",
            impact_en="The paper helped move the field from collecting huge human chain-of-thought datasets toward reward design and reinforcement learning. It showed that strong reasoning can be trained with verifiable rewards and transferred to smaller models, lowering the cost of building reasoning systems.",
            impact_ar="ساعدت الورقة على تحويل اهتمام المجال من جمع مجموعات ضخمة من سلاسل التفكير البشرية نحو تصميم المكافآت والتعلم المعزز. وأظهرت أن الاستدلال القوي يمكن تدريبه بمكافآت قابلة للتحقق ونقله إلى نماذج أصغر، ما يخفض كلفة بناء أنظمة الاستدلال.",
            beginner_en="Imagine a student practising maths with an answer key but no worked solutions. They try a problem, check the final answer, and gradually invent their own scratchpad: checking steps, backing up, trying another route.\\n\\nDeepSeek-R1 does something similar. The model's 'scratchpad' is a chain of thought; reinforcement learning is the coaching signal that rewards correct answers. It is not handed a perfect human solution to imitate.",
            beginner_ar="تخيّل طالبًا يتدرّب على الرياضيات لديه مفتاح إجابات فقط، دون حلول مشروحة. يحاول المسألة، ويتحقق من الإجابة النهائية، ثم يبتكر تدريجيًا طريقة خاصة للتفكير: يراجع الخطوات، ويعود للخلف، ويجرّب طريقًا آخر.\\n\\nيفعل DeepSeek-R1 شيئًا مشابهًا. 'المسودة' التي يكتبها النموذج هي سلسلة التفكير، والتعلم المعزز هو إشارة التدريب التي تكافئ الإجابات الصحيحة. النموذج لا يُعطى حلًا بشريًا مثاليًا ليقلّده.",
            limits_en="The method depends on tasks with checkable answers, so maths, code and structured science are its strongest settings. It can learn shortcuts or reward-hacking strategies, and long reasoning traces cost more to run and are harder to audit. Strong benchmark scores do not automatically transfer to open-ended real-world decisions; safety, interpretability and evaluation remain open questions.",
            limits_ar="تعتمد الطريقة على مهام لها إجابات قابلة للتحقق، لذا تكون الرياضيات والبرمجة والعلوم المنظمة أقوى مجالاتها. وقد يتعلم النموذج اختصارات أو استراتيجيات للتلاعب بالمكافأة، كما أن مسارات التفكير الطويلة تكلّف أكثر وتصعب مراجعتها. ولا تنتقل النتائج القوية في الاختبارات تلقائيًا إلى قرارات واقعية مفتوحة؛ تبقى السلامة وقابلية التفسير والتقييم أسئلة مفتوحة.",
            terms_json=json.dumps(terms, ensure_ascii=False),
            is_published=True,
            is_featured=True,
            display_order=0,
        )
        db.session.add(paper)
        db.session.commit()
        print("✅ First scientific paper journey seeded.")
    except Exception as exc:
        db.session.rollback()
        print(f"⚠️ Scientific paper seed warning: {exc}")


'''
anchor = "def seed_reference_library():"
if "def seed_scientific_paper(" not in s:
    s = s.replace(anchor, seed + anchor, 1)
    print("paper seed function added")

# Call it during startup after tables are created.
s = s.replace("        seed_reference_library()", "        seed_scientific_paper()\n        seed_reference_library()", 1)
p.write_text(s, encoding="utf-8")
