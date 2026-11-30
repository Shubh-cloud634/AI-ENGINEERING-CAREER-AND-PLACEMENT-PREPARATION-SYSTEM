"""Check pack integrity, provenance, split exclusions and answer structure."""
import hashlib,json,re
from pathlib import Path

def verify(root='data/question-packs'):
 root=Path(root);manifest=json.loads((root/'manifest.json').read_text());seen_global={};cross=0;total=0
 for category,meta in manifest['categories'].items():
  path=root/(category+'.jsonl');data=path.read_bytes();assert hashlib.sha256(data).hexdigest()==meta['sha256']
  rows=[json.loads(x) for x in data.decode().strip().split('\n')];assert len(rows)==800
  questions=set();ids=set()
  for r in rows:
   assert r['category']==category and r['reviewed'] is False and r['source'] and r['license'] and r['group_id']
   assert r['id'] not in ids;ids.add(r['id'])
   q=re.sub(r'\s+',' ',r['question']).strip().casefold();assert q and q not in questions;questions.add(q)
   if q in seen_global:cross+=1
   seen_global[q]=category
   assert '/mbpp' not in r['source'] and 'ml-systems-interview-bench' not in r['source']
   if r['question_type']=='mcq':
    assert len(r['options'])==4 and r['answer'] in r['options']
    assert r['option_mapping_new_to_source'][r['answer']]==r['source_answer_letter']
   if r['answer_status']=='programmatically-verified':
    nums=list(map(int,re.findall(r'\d+',r['question'])));assert len(nums)==5
    assert len(set(b-a for a,b in zip(nums,nums[1:])))==1
    assert int(r['answer'])==nums[-1]+nums[1]-nums[0]
  total+=len(rows)
 assert total==manifest['total'];return {'categories':len(manifest['categories']),'total':total,'duplicate_questions_within_categories':0,'cross_category_exact_overlaps':cross,'content_correctness':'Not certified. Source answers and scenario rubrics require review.'}
if __name__=='__main__':print(json.dumps(verify(),indent=2))
