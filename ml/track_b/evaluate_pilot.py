"""Paired frozen-base vs adapter evaluation on a fixed held-out pilot set.
Keyword checks are narrow diagnostics, not calibrated quality or hiring scores.
"""
import argparse,json,re,time
from pathlib import Path
from contextlib import nullcontext
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer,BitsAndBytesConfig
from peft import PeftModel,prepare_model_for_kbit_training
from .train import examples,collate

def diagnostic(category,text):
 s=text.lower();negative=any(x in s for x in ['no','not','never','avoid'])
 if category=='aptitude':return bool(re.search(r'(?<!\d)600(?!\d)',s))
 if category=='verbal':return 'results are ready' in s
 if category=='sql':return 'count(*)' in s.replace(' ','')
 if category=='coding':return 'sort' in s and negative
 if category=='communication_hinglish':return len(set(re.findall(r'\b(?:hai|mein|karo|mat|ko|se|aur)\b',s)))>=2 and 'hash' in s
 rules={'hr':['lead','initiative'],'behavioral':['hypothetical','fabricat','honest'],'logical_reasoning':['all'],'resume_jd':['docker'],'system_design':['server','authoriz'],'project_discussion':['correct','evaluat','example'],'study_planning':['concept','understand','reason'],'mcq_ai_ml':['leak','test'],'mcq_frontend':['saniti','text','script'],'mcq_devops':['safe','attack','vulnerab'],'mcq_sap':['experience','honest'],'technical_cs':['different','collision']}
 return negative and any(term in s for term in rules[category])

def main(a):
 root=Path(a.data);rows=[json.loads(x) for x in (root/'test.jsonl').read_text(encoding='utf-8').split('\n') if x]
 tok=AutoTokenizer.from_pretrained(a.model,local_files_only=True);tok.pad_token=tok.eos_token
 base=AutoModelForCausalLM.from_pretrained(a.model,local_files_only=True,quantization_config=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.bfloat16),device_map={'':0},torch_dtype=torch.bfloat16)
 base=prepare_model_for_kbit_training(base,use_gradient_checkpointing=False)
 model=PeftModel.from_pretrained(base,a.adapter);model.eval()
 encoded=examples(root/'test.jsonl',tok,256);assert len(encoded)==len(rows)
 output={'purpose':'Paired pilot diagnostics only; not a representative or independent benchmark','test_count':len(rows),'generation':{'do_sample':False,'max_new_tokens':128},'runs':{}}
 for name in ['base','adapter']:
  generated=[];total=0;count=0
  with (model.disable_adapter() if name=='base' else nullcontext()),torch.inference_mode():
   for row,encoded_row in zip(rows,encoded):
    batch={k:v.to('cuda') for k,v in collate([encoded_row],tok.pad_token_id).items()};n=(batch['labels'][:,1:]!=-100).sum().item()
    loss=model(**batch).loss.item();total+=loss*n;count+=n
    prompt=tok.apply_chat_template(row['messages'][:-1],tokenize=False,add_generation_prompt=True)
    inputs=tok(prompt,return_tensors='pt',add_special_tokens=False).to('cuda');start=time.monotonic()
    result=model.generate(**inputs,max_new_tokens=128,do_sample=False,pad_token_id=tok.pad_token_id,use_cache=True)
    new=result[0,inputs['input_ids'].shape[1]:];answer=tok.decode(new,skip_special_tokens=True)
    ended=bool(new[-1].item() in ([tok.eos_token_id] if isinstance(tok.eos_token_id,int) else tok.eos_token_id))
    generated.append({'id':row['id'],'category':row['category'],'question':row['messages'][1]['content'],'reference':row['messages'][-1]['content'],'answer':answer,'diagnostic_pass':diagnostic(row['category'],answer),'hit_token_limit':len(new)==128 and not ended,'seconds':round(time.monotonic()-start,3)})
    print(name,row['id'],generated[-1]['diagnostic_pass'],flush=True)
  output['runs'][name]={'test_loss':total/count,'diagnostic_pass_count':sum(x['diagnostic_pass'] for x in generated),'token_limit_count':sum(x['hit_token_limit'] for x in generated),'examples':generated}
 b=output['runs']['base'];c=output['runs']['adapter'];relative=(b['test_loss']-c['test_loss'])/b['test_loss']
 output['release_gate']={'minimum_relative_test_loss_improvement':.02,'minimum_diagnostic_pass_fraction':.9,'relative_test_loss_improvement':relative,'no_diagnostic_regression':c['diagnostic_pass_count']>=b['diagnostic_pass_count'],'no_token_limit_hits':c['token_limit_count']==0,'quantitative_pass':relative>=.02 and c['diagnostic_pass_count']/len(rows)>=.9 and c['diagnostic_pass_count']>=b['diagnostic_pass_count'] and c['token_limit_count']==0,'qualitative_review_required':True,'automatically_promoted':False}
 Path(a.out).write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(output['release_gate'],indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--model',default='ml/models/qwen-1.5b');p.add_argument('--adapter',default='ml/outputs/placement-pilot-v1');p.add_argument('--data',default='data/curated-pilot-v1');p.add_argument('--out',default='docs/validation/placement-pilot-evaluation.json');main(p.parse_args())
