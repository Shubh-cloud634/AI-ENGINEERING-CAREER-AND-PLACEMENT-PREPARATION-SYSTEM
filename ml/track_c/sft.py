"""Optional supervised instruction tuning for the custom Track C model.
Use the same reviewed grouped splits, own tokenizer and a pretrained Track C checkpoint.
"""
import argparse,json,math
from pathlib import Path
import torch
from tokenizers import Tokenizer
from .model import Config,TinyLM

def load_rows(path,tokenizer,context):
    rows=[]
    for line in Path(path).read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():continue
        row=json.loads(line)
        if not row.get('reviewed'):raise ValueError('Only reviewed examples can be instruction tuned')
        ids=[];labels=[]
        for m in row['messages']:
            prefix=tokenizer.encode(m['role']+': ').ids
            content=tokenizer.encode(m['content']+'\n').ids
            ids.extend(prefix+content);labels.extend([-100]*len(prefix)+(content if m['role']=='assistant' else [-100]*len(content)))
        for start in range(0,len(ids)-1,context):
            x=ids[start:start+context];y=labels[start+1:start+context+1]
            x=x[:len(y)]
            if y and any(t!=-100 for t in y):rows.append((torch.tensor([x]),torch.tensor([y])))
    if not rows:raise ValueError('No assistant targets found in '+str(path))
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True);p.add_argument('--tokenizer',required=True);p.add_argument('--data',required=True);p.add_argument('--out',default='ml/outputs/track-c-sft');p.add_argument('--epochs',type=int,default=2);a=p.parse_args()
    torch.manual_seed(42);state=torch.load(a.checkpoint,map_location='cpu',weights_only=True);model=TinyLM(Config(**state['config']));model.load_state_dict(state['model']);tokenizer=Tokenizer.from_file(a.tokenizer)
    train=load_rows(Path(a.data)/'train.jsonl',tokenizer,model.config.context);validation=load_rows(Path(a.data)/'validation.jsonl',tokenizer,model.config.context);optimizer=torch.optim.AdamW(model.parameters(),lr=1e-4);out=Path(a.out);out.mkdir(parents=True,exist_ok=True);metrics=[]
    for epoch in range(a.epochs):
        model.train()
        for index in torch.randperm(len(train)):
            x,y=train[index];optimizer.zero_grad();_,loss=model(x,y);loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);optimizer.step()
        model.eval();total=count=0
        with torch.no_grad():
            for x,y in validation:
                _,loss=model(x,y);n=(y!=-100).sum().item();total+=loss.item()*n;count+=n
        metrics.append({'epoch':epoch+1,'assistant_validation_loss':total/count});print(metrics[-1])
    torch.save({'model':model.state_dict(),'config':state['config']},out/'checkpoint.pt')
    (out/'metrics.json').write_text(json.dumps({'config':vars(a),'metrics':metrics,'note':'Research output; not automatically promoted to the product.'},indent=2))
