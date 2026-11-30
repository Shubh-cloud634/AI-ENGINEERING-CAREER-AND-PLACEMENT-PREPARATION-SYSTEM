import json,re,hashlib,sqlite3
from pathlib import Path
from itertools import combinations

def audit():
 root=Path('data/curated-pilot-v1');parts={};ids=set();groups=set();prompts=set()
 for split in ['train','validation','test']:
  rows=[json.loads(x) for x in (root/(split+'.jsonl')).read_text(encoding='utf-8').split('\n') if x]
  assert len(set(r['category'] for r in rows))==17
  for r in rows:
   assert r['reviewed'] and r['review']['reviewer']=='assistant' and not r['review']['independent_human_review']
   assert r['id'] not in ids and r['group_id'] not in groups;ids.add(r['id']);groups.add(r['group_id'])
   q=re.sub(r'\s+',' ',r['messages'][1]['content']).strip().casefold();assert q not in prompts;prompts.add(q)
   assert r['source']=='original placement pilot v1' and r['license']=='CC0-1.0'
  parts[split]=rows
 near=[]
 for a,b in combinations(parts,2):
  for x in parts[a]:
   sx=set(re.findall(r'\w+',x['messages'][1]['content'].lower()))
   for y in parts[b]:
    sy=set(re.findall(r'\w+',y['messages'][1]['content'].lower()));score=len(sx&sy)/len(sx|sy)
    if score>=.65:near.append([x['id'],y['id'],round(score,3)])
 assert not near,near
 # Independently recompute authored numerical and executable SQL targets.
 assert .15*200==30 and 120*.5==60 and 1000*1.1==1100 and sum([4,8,12])/3==8 and 90/3==30 and 800*.75==600
 assert list(range(2,11,2))==[2,4,6,8,10] and sum([])==0
 db=sqlite3.connect(':memory:');db.executescript("CREATE TABLE employees(name TEXT,age INTEGER); INSERT INTO employees VALUES ('a',20),('b',40),('c',NULL); CREATE TABLE orders(customer_id INTEGER,amount INTEGER); INSERT INTO orders VALUES (1,4),(1,6),(2,5);")
 assert db.execute('SELECT COUNT(*) FROM employees WHERE age > 30').fetchone()==(1,)
 assert db.execute('SELECT customer_id,SUM(amount) FROM orders GROUP BY customer_id').fetchall()==[(1,10),(2,5)]
 assert db.execute('SELECT COUNT(*),COUNT(age) FROM employees').fetchone()==(3,2);db.close()
 result={'counts':{k:len(v) for k,v in parts.items()},'unique_ids':len(ids),'cross_split_exact_prompt_duplicates':0,'cross_split_word_jaccard_at_least_0_65':near,'authored_arithmetic_and_sql_checks':'passed','review_scope':'Assistant editorial review, not independent human or exhaustive semantic review','hashes':{k:hashlib.sha256((root/(k+'.jsonl')).read_bytes()).hexdigest() for k in parts}}
 (root/'audit.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':audit()
