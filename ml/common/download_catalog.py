"""Download versioned placement datasets into a review-only catalog.
No code from dataset repositories is executed; no row is automatically training-approved.
"""
import argparse,hashlib,json,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from huggingface_hub import HfApi,hf_hub_download
from datasets import load_dataset
CATALOG={
 'coding_alpaca':dict(repo='sahil2801/CodeAlpaca-20k',limit=5000,split='train',domain='coding instructions',purpose='review-candidate',file='code_alpaca_20k.json'),
 'placement_mcq':dict(repo='haoxianc/rudrakumargupta_prepmaster-placement-and-interview-quiz-questions',limit=10000,split='train',domain='technical/verbal/quantitative MCQ',purpose='review-candidate',file='Placement_Interview_Quiz_Questions.csv'),
 'hinglish':dict(repo='DSMJ910/hinglish-instruct-10k',limit=5000,split='train',domain='Hinglish communication',purpose='review-candidate'),
 'systems_eval':dict(repo='Max00035/ml-systems-interview-bench',limit=1000,split='train',domain='ML systems interview',purpose='evaluation-only',file='data/questions.jsonl'),
 'system_design':dict(repo='devpkprajapati/ai-system-design-instruct',limit=1000,split='train',domain='AI system design',purpose='review-candidate'),
 'coding':dict(repo='nvidia/OpenCodeInstruct',limit=1000,split='train',domain='coding',purpose='review-candidate'),
 'sql':dict(repo='b-mc2/sql-create-context',limit=10000,split='train',domain='SQL/DBMS',purpose='review-candidate',file='sql_create_context_v4.json'),
 'aptitude_math':dict(repo='openai/gsm8k',limit=10000,split='train',config='main',domain='quantitative aptitude',purpose='review-candidate'),
 'aptitude_placement':dict(repo='Prathamesh25/aptitude-qa-dataset',limit=5000,split='train',domain='placement aptitude/reasoning',purpose='review-candidate'),
 'mcq_easy':dict(repo='allenai/ai2_arc',limit=5000,split='train',config='ARC-Easy',domain='science MCQ/reasoning',purpose='review-candidate-share-alike'),
 'mcq_challenge':dict(repo='allenai/ai2_arc',limit=5000,split='train',config='ARC-Challenge',domain='science MCQ/reasoning',purpose='review-candidate-share-alike'),
 'interview_bank':dict(repo='adithegod/asked_before_cs_interview_questions',limit=10000,split='train',config='questions',domain='CS/behavioral/aptitude/verbal',purpose='question-only'),
 'hr_behavioral':dict(repo='MUGILAN33/hr-interview-dataset',limit=10000,split='train',domain='HR/behavioral answers',purpose='quarantine-license-unverified',file='hr_interview_questions_dataset.json'),
 'hr_competency':dict(repo='Jainamshahhh/hr-ops-tools',limit=20000,split='train',domain='HR interview generation/resume/job descriptions',purpose='review-candidate',file='hr_ops_train.jsonl'),
 'resume':dict(repo='michaelozon/candidate-matching-synthetic',limit=10000,split='resumes',domain='resume skills',purpose='review-candidate'),
 'conversation':dict(repo='OpenAssistant/oasst1',limit=5000,split='train',domain='communication/dialogue',purpose='review-candidate'),
 'coding_eval':dict(repo='google-research-datasets/mbpp',limit=1000,split='test',config='sanitized',domain='coding',purpose='evaluation-only'),
}
def acquire(key,out):
 spec=CATALOG[key];folder=Path(out)/key;folder.mkdir(parents=True,exist_ok=True)
 info=HfApi().dataset_info(spec['repo'],files_metadata=True);rev=info.sha
 license=info.card_data.get('license') if info.card_data else None
 manifest={**spec,'revision':rev,'card_license':license,'reviewed':False,'status':'downloading'}
 if not license:manifest['purpose']='quarantine-license-unverified'
 try:
  card=hf_hub_download(spec['repo'],'README.md',repo_type='dataset',revision=rev)
  shutil.copyfile(card,folder/'SOURCE_CARD.md')
 except Exception as e:manifest['card_note']=type(e).__name__
 for filename in [x.rfilename for x in info.siblings if x.rfilename.lower() in ('license','license.md','license.txt','notice')]:
  shutil.copyfile(hf_hub_download(spec['repo'],filename,repo_type='dataset',revision=rev),folder/Path(filename).name)
 (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 try:
  if manifest['purpose']=='quarantine-license-unverified':
   raise ValueError('Metadata only: missing license. Use original scenario pack instead.')
  if spec.get('file'):
   local=hf_hub_download(spec['repo'],spec['file'],repo_type='dataset',revision=rev)
   ds=load_dataset('csv' if spec['file'].endswith('.csv') else 'json',data_files=local,split='train',streaming=True)
  else:ds=load_dataset(spec['repo'],spec.get('config'),split=spec['split'],revision=rev,streaming=True)
  count=0;seen=set();duplicates=0;digest=hashlib.sha256();temp=folder/'raw.jsonl.partial'
  with temp.open('w',encoding='utf-8',newline='\n') as f:
   for raw in ds.take(spec['limit']):
    fingerprint=hashlib.sha256(json.dumps(raw,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    if fingerprint in seen:duplicates+=1;continue
    seen.add(fingerprint)
    row={'source':spec['repo'],'revision':rev,'source_split':spec['split'],'license':license,'purpose':manifest['purpose'],'reviewed':False,'row_sha256':fingerprint,'raw':raw}
    line=json.dumps(row,ensure_ascii=False)+'\n';f.write(line);digest.update(line.encode());count+=1
  temp.replace(folder/'raw.jsonl')
  manifest.update(status='downloaded',rows=count,exact_duplicates_removed=duplicates,sha256=digest.hexdigest(),bytes=(folder/'raw.jsonl').stat().st_size)
 except Exception as e:manifest.update(status='failed',error=str(e)[:500])
 (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');return key,manifest
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',default='ml/data/placement-catalog');p.add_argument('--sources',nargs='+',choices=list(CATALOG),default=list(CATALOG));a=p.parse_args()
 with ThreadPoolExecutor(max_workers=2) as pool:
  jobs=[pool.submit(acquire,k,a.out) for k in a.sources]
  for job in as_completed(jobs):
   try:
    key,m=job.result();print(key,m['status'],m.get('rows'),m.get('error',''),flush=True)
   except Exception as e:print('FAILED',type(e).__name__,str(e)[:200],flush=True)
