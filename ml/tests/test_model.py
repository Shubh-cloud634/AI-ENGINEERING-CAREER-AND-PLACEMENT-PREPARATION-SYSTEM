import pytest
torch=pytest.importorskip('torch')
from ml.track_c.model import TinyLM,Config

def test_causal_attention_and_gradient():
    torch.manual_seed(1);model=TinyLM(Config(vocab_size=64,dim=32,layers=2,heads=4,context=16,dropout=0));model.eval()
    a=torch.randint(0,64,(2,8));b=a.clone();b[:,5:]=(b[:,5:]+1)%64
    first,_=model(a);second,_=model(b)
    assert torch.allclose(first[:,:5],second[:,:5],atol=1e-6)
    _,loss=model(a,torch.randint(0,64,(2,8)));loss.backward()
    assert torch.isfinite(loss) and model.embed.weight.grad is not None
    assert model.head.weight is model.embed.weight

def test_context_and_generation():
    model=TinyLM(Config(vocab_size=32,dim=16,layers=1,heads=2,context=4))
    with pytest.raises(ValueError):model(torch.ones(1,5,dtype=torch.long))
    assert model.generate(torch.ones(1,2,dtype=torch.long),3).shape==(1,5)
