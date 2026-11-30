"""Fetch bounded, revision-pinned public samples for review, never auto-approve."""
import argparse,json
from pathlib import Path
from huggingface_hub import HfApi
from datasets import load_dataset
SOURCES={
 'coding':('nvidia/OpenCodeInstruct','train',None,'cc-by-4.0'),
 'resume':('michaelozon/candidate-matching-synthetic','resumes',None,'mit'),
 'conversation':('OpenAssistant/oasst1','train',None,'apache-2.0'),
 'evaluation':('google-research-datasets/mbpp','test','sanitized','cc-by-4.0'),
}
def acquire(key,limit,out):
 repo,split,config,license=SOURCES[key]
 info=HfApi().dataset_info(repo);revision=info.sha
 folder=Path(out)/key;folder.mkdir(parents=True,exist_ok=True)
 manifest={'dataset':repo,'revision':revision,'split':split,'config':config,'card_license':license,'purpose':'evaluation-only' if key=='evaluation' else 'review-candidate','reviewed':False,'requested_rows':limit}
 (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 ds=load_dataset(repo,config,split=split,revision=revision,streaming=True)
 count=0
 with (folder/'raw.jsonl').open('w',encoding='utf-8') as f:
  for row in ds.take(limit):
   f.write(json.dumps({'source':repo,'revision':revision,'license':license,'reviewed':False,'raw':row},ensure_ascii=False)+'\n');count+=1
 manifest['downloaded_rows']=count
 (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');return manifest
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',choices=list(SOURCES),required=True);p.add_argument('--limit',type=int,default=100);p.add_argument('--out',default='ml/data/qwen-review');a=p.parse_args()
 if not 1<=a.limit<=1000:p.error('Use a bounded sample of 1..1000 rows.')
 print(json.dumps(acquire(a.source,a.limit,a.out),indent=2))
