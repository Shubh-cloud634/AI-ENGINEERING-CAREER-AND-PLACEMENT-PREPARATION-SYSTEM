"""Export the public practice catalogue without hidden tests or reference functions."""
import sys,json,hashlib
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from app.modules.coding import PROBLEMS,TESTS
out=ROOT/'data'/'coding-practice';out.mkdir(parents=True,exist_ok=True)
payload=json.dumps(PROBLEMS,ensure_ascii=False,indent=2)+'\n'
(out/'questions.json').write_bytes(payload.encode('utf-8'))
manifest={'date':'2026-11-25','questions':len(PROBLEMS),'parameterized_families':32,'variants_per_family':10,'foundational_questions':2,'topics':dict(Counter(p['topic'] for p in PROBLEMS)),'hidden_test_cases':sum(len(v) for v in TESTS.values()),'questions_sha256':hashlib.sha256(payload.encode()).hexdigest(),'source':'Original project-authored algorithm practice variants; not imported from unreviewed fine-tuning packs','review_scope':'Executable reference examples and edge regression checks; not independent expert review','training_approved':False}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(json.dumps(manifest,indent=2))
