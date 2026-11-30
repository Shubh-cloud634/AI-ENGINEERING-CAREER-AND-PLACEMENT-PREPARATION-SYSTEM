import argparse
import torch
from tokenizers import Tokenizer
from .model import Config,TinyLM
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True);p.add_argument('--tokenizer',required=True);p.add_argument('--prompt',required=True);p.add_argument('--tokens',type=int,default=60);a=p.parse_args()
    checkpoint=torch.load(a.checkpoint,map_location='cpu',weights_only=True);model=TinyLM(Config(**checkpoint['config']));model.load_state_dict(checkpoint['model']);tokenizer=Tokenizer.from_file(a.tokenizer)
    ids=tokenizer.encode(a.prompt).ids
    if not ids:p.error('Prompt must contain tokens')
    print(tokenizer.decode(model.generate(torch.tensor([ids]),a.tokens)[0].tolist()))
