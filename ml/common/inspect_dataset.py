"""Inspect a small public dataset sample. Nothing is automatically marked training-ready."""
import argparse, json
from pathlib import Path
from datasets import load_dataset
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('dataset');p.add_argument('--split',default='train');p.add_argument('--config');p.add_argument('--revision',required=True,help='Pin a reviewed dataset revision');p.add_argument('--limit',type=int,default=20);p.add_argument('--out',default='ml/data/inspection.jsonl');a=p.parse_args()
    if not 1<=a.limit<=1000: p.error('limit must be 1..1000')
    ds=load_dataset(a.dataset,a.config,split=a.split,revision=a.revision,streaming=True)
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8') as f:
        for row in ds.take(a.limit): f.write(json.dumps({'dataset':a.dataset,'revision':a.revision,'reviewed':False,'raw':row},ensure_ascii=False)+'\n')
    print(path)
