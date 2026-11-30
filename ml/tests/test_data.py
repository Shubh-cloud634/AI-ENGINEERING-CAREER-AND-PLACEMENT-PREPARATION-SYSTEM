import json
from ml.common.prepare import prepare

def test_split_group_dedup_and_review(tmp_path):
    rows=[]
    for i in range(100):
        rows.append({'messages':[{'role':'user','content':f'Question {i}'},{'role':'assistant','content':f'Answer {i}'}],'source':'original','license':'CC0','group_id':f'group-{i//2}','reviewed':True})
    rows.extend([rows[0],{**rows[1],'reviewed':False}])
    source=tmp_path/'source.jsonl';source.write_text('\n'.join(json.dumps(r) for r in rows));out=tmp_path/'split';report=prepare(source,out)
    assert sum(report['counts'].values())==100 and report['rejected']==1
    groups=[]
    for name in ('train','validation','test'):groups.append({json.loads(line)['group_id'] for line in (out/(name+'.jsonl')).read_text().splitlines()})
    assert not(groups[0]&groups[1] or groups[0]&groups[2] or groups[1]&groups[2])
