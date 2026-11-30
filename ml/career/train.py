"""Structured career classifier. CSV: group_id, eight skill features (0..1), role.
Uses group-based train/validation separation. Supply real reviewed labels, not demo heuristics.
"""
import argparse,csv,json,hashlib
from pathlib import Path
import torch
from torch import nn
FEATURES=['python','sql','dsa','oop','communication','react','machine_learning','git']
class CareerModel(nn.Module):
    def __init__(self,roles):super().__init__();self.layers=nn.Sequential(nn.Linear(8,32),nn.ReLU(),nn.Dropout(.2),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,roles))
    def forward(self,x):return self.layers(x)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('csv');p.add_argument('--out',default='ml/outputs/career');p.add_argument('--epochs',type=int,default=100);a=p.parse_args();torch.manual_seed(42)
    rows=list(csv.DictReader(open(a.csv,encoding='utf-8-sig')));roles=sorted({r['role'] for r in rows});train=[];valid=[]
    if len(roles)<2:raise ValueError('Need at least two roles')
    for r in rows:
        features=[float(r[k]) for k in FEATURES]
        if any(not 0<=v<=1 for v in features):raise ValueError('Features must be 0..1')
        item=(features,roles.index(r['role']))
        (valid if int(hashlib.sha256(r['group_id'].encode()).hexdigest()[:8],16)%5==0 else train).append(item)
    if not train or not valid:raise ValueError('Need independent training and validation groups')
    x=torch.tensor([r[0] for r in train]);y=torch.tensor([r[1] for r in train]);vx=torch.tensor([r[0] for r in valid]);vy=torch.tensor([r[1] for r in valid])
    model=CareerModel(len(roles));opt=torch.optim.AdamW(model.parameters(),lr=.001)
    for _ in range(a.epochs):model.train();opt.zero_grad();loss=nn.functional.cross_entropy(model(x),y);loss.backward();opt.step()
    model.eval()
    with torch.no_grad():pred=model(vx).argmax(-1);accuracy=(pred==vy).float().mean().item()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True);torch.save(model.state_dict(),out/'model.pt')
    (out/'metadata.json').write_text(json.dumps({'roles':roles,'features':FEATURES,'validation_accuracy':accuracy,'train':len(train),'validation':len(valid),'status':'Research only; audit labels, per-role recall and calibration before serving.'},indent=2))
