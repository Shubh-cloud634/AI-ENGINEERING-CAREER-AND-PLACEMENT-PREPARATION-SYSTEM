"""Deduplicate reviewed JSONL and split by source group, never individual turns.
Input: {messages:[{role,content}], source, license, group_id, reviewed:true}.
"""
import argparse, hashlib, json
from pathlib import Path

def prepare(source, destination):
    buckets={'train':[],'validation':[],'test':[]};seen=set();groups={};rejected=0
    for line in Path(source).read_text(encoding='utf-8-sig').split('\n'):
        if not line.strip(): continue
        row=json.loads(line)
        if not row.get('reviewed') or not all(row.get(k) for k in ('source','license','group_id','messages')): rejected+=1;continue
        messages=row['messages']
        if not isinstance(messages,list) or not all(isinstance(m,dict) and m.get('role') in ('system','user','assistant') and isinstance(m.get('content'),str) and m['content'].strip() for m in messages) or not any(m['role']=='assistant' for m in messages): rejected+=1;continue
        # Identical conversations cannot cross partitions even when group IDs differ.
        fingerprint=hashlib.sha256(json.dumps(messages,sort_keys=True).encode()).hexdigest()
        if fingerprint in seen: continue
        seen.add(fingerprint)
        group=str(row['group_id'])
        n=int(hashlib.sha256(group.encode()).hexdigest()[:8],16)%100
        split='train' if n<80 else 'validation' if n<90 else 'test'
        groups[group]=split;buckets[split].append(row)
    out=Path(destination);out.mkdir(parents=True,exist_ok=True)
    for split,rows in buckets.items():
        (out/(split+'.jsonl')).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    report={'counts':{k:len(v) for k,v in buckets.items()},'rejected':rejected,'unique_groups':len(groups),'source_sha256':hashlib.sha256(Path(source).read_bytes()).hexdigest()}
    (out/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('destination');a=p.parse_args();print(json.dumps(prepare(a.source,a.destination),indent=2))
