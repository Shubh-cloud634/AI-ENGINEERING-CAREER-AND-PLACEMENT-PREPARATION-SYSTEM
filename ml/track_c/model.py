"""Small decoder-only Transformer: causal RoPE attention, RMSNorm, SwiGLU."""
from dataclasses import dataclass
import torch
from torch import nn
import torch.nn.functional as F
@dataclass
class Config:
    vocab_size:int=2048
    dim:int=128
    layers:int=4
    heads:int=4
    context:int=128
    dropout:float=.1
class RMSNorm(nn.Module):
    def __init__(self,dim):super().__init__();self.weight=nn.Parameter(torch.ones(dim))
    def forward(self,x):return x*torch.rsqrt(x.float().square().mean(-1,keepdim=True)+1e-6).to(x.dtype)*self.weight
class Attention(nn.Module):
    def __init__(self,c):
        super().__init__();self.heads=c.heads;self.width=c.dim//c.heads;self.dropout=c.dropout
        if c.dim%c.heads or self.width%2:raise ValueError('Head dimension must be an even integer')
        self.qkv=nn.Linear(c.dim,3*c.dim,bias=False);self.out=nn.Linear(c.dim,c.dim,bias=False)
        self.register_buffer('freq',1/(10000**(torch.arange(0,self.width,2).float()/self.width)),persistent=False)
    def rope(self,x):
        angle=torch.outer(torch.arange(x.shape[-2],device=x.device),self.freq)
        cos,sin=angle.cos().to(x.dtype),angle.sin().to(x.dtype)
        even,odd=x[...,0::2],x[...,1::2]
        return torch.stack((even*cos-odd*sin,even*sin+odd*cos),dim=-1).flatten(-2)
    def forward(self,x):
        b,t,d=x.shape;q,k,v=self.qkv(x).view(b,t,3,self.heads,self.width).permute(2,0,3,1,4).unbind(0)
        out=F.scaled_dot_product_attention(self.rope(q),self.rope(k),v,is_causal=True,dropout_p=self.dropout if self.training else 0)
        return self.out(out.transpose(1,2).contiguous().view(b,t,d))
class Block(nn.Module):
    def __init__(self,c):
        super().__init__();self.n1=RMSNorm(c.dim);self.n2=RMSNorm(c.dim);self.attn=Attention(c)
        hidden=4*c.dim;self.gate=nn.Linear(c.dim,hidden,bias=False);self.up=nn.Linear(c.dim,hidden,bias=False);self.down=nn.Linear(hidden,c.dim,bias=False);self.drop=nn.Dropout(c.dropout)
    def forward(self,x):
        x=x+self.drop(self.attn(self.n1(x)));h=self.n2(x)
        return x+self.drop(self.down(F.silu(self.gate(h))*self.up(h)))
class TinyLM(nn.Module):
    def __init__(self,c):
        super().__init__();self.config=c;self.embed=nn.Embedding(c.vocab_size,c.dim);self.blocks=nn.Sequential(*[Block(c) for _ in range(c.layers)]);self.norm=RMSNorm(c.dim);self.head=nn.Linear(c.dim,c.vocab_size,bias=False);self.head.weight=self.embed.weight
        self.apply(self.init)
    @staticmethod
    def init(m):
        if isinstance(m,(nn.Linear,nn.Embedding)):nn.init.normal_(m.weight,std=.02)
    def forward(self,ids,targets=None):
        if ids.shape[1]>self.config.context:raise ValueError('Context limit exceeded')
        logits=self.head(self.norm(self.blocks(self.embed(ids))))
        loss=F.cross_entropy(logits.reshape(-1,logits.shape[-1]),targets.reshape(-1)) if targets is not None else None
        return logits,loss
    @torch.no_grad()
    def generate(self,ids,tokens=60,temperature=.8):
        self.eval()
        for _ in range(tokens):
            logits,_=self(ids[:,-self.config.context:]);probs=(logits[:,-1]/max(temperature,.01)).softmax(-1)
            ids=torch.cat([ids,torch.multinomial(probs,1)],dim=1)
        return ids
