"""Pretrain with an explicit, separate validation corpus and reproducible checkpoints."""
import argparse, hashlib, json, math
from dataclasses import asdict
from pathlib import Path
import torch
from tokenizers import Tokenizer
from .model import Config,TinyLM

def main(a):
    torch.manual_seed(a.seed);device='cuda' if torch.cuda.is_available() else 'cpu'
    tokenizer=Tokenizer.from_file(a.tokenizer)
    train_text=Path(a.train).read_text(encoding='utf-8-sig');valid_text=Path(a.validation).read_text(encoding='utf-8-sig')
    if train_text.strip()==valid_text.strip():raise ValueError('Training and validation corpora must differ')
    train=torch.tensor(tokenizer.encode(train_text).ids);valid=torch.tensor(tokenizer.encode(valid_text).ids)
    c=Config(vocab_size=tokenizer.get_vocab_size(),dim=a.dim,layers=a.layers,heads=a.heads,context=a.context)
    if min(len(train),len(valid))<=c.context:raise ValueError('Both corpora need more tokens than context length')
    model=TinyLM(c).to(device);optimizer=torch.optim.AdamW(model.parameters(),lr=a.lr,weight_decay=.1)
    start=0;tokens=0
    if a.resume:
        checkpoint=torch.load(a.resume,map_location=device,weights_only=True)
        if checkpoint['config']!=asdict(c):raise ValueError('Checkpoint configuration mismatch')
        model.load_state_dict(checkpoint['model']);optimizer.load_state_dict(checkpoint['optimizer']);start=checkpoint['step'];tokens=checkpoint['tokens']
        torch.set_rng_state(checkpoint['rng'].cpu())
    def batch(data):
        starts=torch.randint(len(data)-c.context,(a.batch,))
        return torch.stack([data[i:i+c.context] for i in starts]).to(device),torch.stack([data[i+1:i+c.context+1] for i in starts]).to(device)
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True);metrics=[]
    for step in range(start,a.steps):
        model.train();x,y=batch(train);optimizer.zero_grad()
        lr=a.lr*min(1,(step+1)/max(1,a.steps//10))*.5*(1+math.cos(math.pi*step/a.steps))
        for group in optimizer.param_groups:group['lr']=lr
        _,loss=model(x,y)
        if not torch.isfinite(loss):raise RuntimeError('Non-finite loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);optimizer.step();tokens+=x.numel()
        if (step+1)%a.evaluate_every==0 or step+1==a.steps:
            model.eval();total=count=0
            with torch.no_grad():
                # Deterministic, complete non-overlapping validation blocks.
                for i in range(0,len(valid)-c.context,c.context):
                    vx=valid[i:i+c.context][None].to(device);vy=valid[i+1:i+c.context+1][None].to(device)
                    _,vl=model(vx,vy);total+=vl.item()*vy.numel();count+=vy.numel()
            val=total/count;entry={'step':step+1,'train_loss':loss.item(),'validation_loss':val,'perplexity':math.exp(min(val,30)),'tokens':tokens};metrics.append(entry);print(entry)
            torch.save({'model':model.state_dict(),'optimizer':optimizer.state_dict(),'config':asdict(c),'step':step+1,'tokens':tokens,'rng':torch.get_rng_state()},out/'checkpoint.pt')
    report={'config':vars(a),'parameters':sum(p.numel() for p in model.parameters()),'device':device,'train_sha256':hashlib.sha256(train_text.encode()).hexdigest(),'validation_sha256':hashlib.sha256(valid_text.encode()).hexdigest(),'metrics':metrics,'warning':'A smoke run proves plumbing only, not language quality.'}
    (out/'metrics.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--validation',required=True);p.add_argument('--tokenizer',required=True);p.add_argument('--out',default='ml/outputs/track-c');p.add_argument('--steps',type=int,default=1000);p.add_argument('--context',type=int,default=128);p.add_argument('--dim',type=int,default=128);p.add_argument('--layers',type=int,default=4);p.add_argument('--heads',type=int,default=4);p.add_argument('--batch',type=int,default=8);p.add_argument('--lr',type=float,default=3e-4);p.add_argument('--evaluate-every',type=int,default=100);p.add_argument('--seed',type=int,default=42);p.add_argument('--resume');main(p.parse_args())
