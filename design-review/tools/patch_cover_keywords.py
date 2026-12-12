from pathlib import Path

p = Path("app/editorial_art.py")
s = p.read_text(encoding="utf-8")
old = '''("invest", "funding", "market", "money", "startup", "business",
                                     "revenue", "valuation", "economy", "pricing")'''
new = '''("invest", "funding", "market", "money", "startup", "business",
                                     "revenue", "valuation", "economy", "pricing", "job", "wage")'''
s = s.replace(old, new, 1)
old = '''("climate", "energy", "emissions", "environment", "sustainability",
                                     "weed", "pesticide", "farm", "crop", "laser", "agriculture")'''
new = '''("climate", "energy", "emissions", "environment", "sustainability",
                                     "weed", "pesticide", "farm", "crop", "laser", "agriculture",
                                     "power", "grid", "datacenter", "data center", "pollution")'''
s = s.replace(old, new, 1)
old = '''("chip", "gpu", "processor", "computer", "model", "coding",
                                     "software", "agent", "nvidia")'''
new = '''("chip", "gpu", "processor", "computer", "model", "coding",
                                     "software", "agent", "nvidia", "gpt", "llm")'''
s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
print("mapping broadened")
