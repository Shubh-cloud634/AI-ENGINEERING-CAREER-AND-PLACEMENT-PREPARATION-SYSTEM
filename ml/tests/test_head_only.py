import torch
from transformers import Qwen2Config,Qwen2ForCausalLM
from ml.track_b.freeze import freeze_except_output_head

def test_only_head_changes_and_roundtrip_keeps_embedding_frozen(tmp_path):
    torch.manual_seed(42)
    model=Qwen2ForCausalLM(Qwen2Config(vocab_size=32,hidden_size=16,intermediate_size=32,num_hidden_layers=2,num_attention_heads=2,num_key_value_heads=2,tie_word_embeddings=True))
    assert model.lm_head.weight is model.model.embed_tokens.weight
    model.eval();tokens=torch.tensor([[1,2,3,4,5]])
    with torch.no_grad():before_logits=model(tokens).logits.clone()
    report=freeze_except_output_head(model)
    assert report['trainable_names']==['lm_head.weight']
    with torch.no_grad():assert torch.equal(before_logits,model(tokens).logits)
    before={k:v.detach().clone() for k,v in model.named_parameters()}
    optimizer=torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],lr=.01)
    model(tokens,labels=tokens).loss.backward();optimizer.step()
    changed=[k for k,v in model.named_parameters() if not torch.equal(before[k],v)]
    assert changed==['lm_head.weight']
    assert all(p.grad is None for k,p in model.named_parameters() if k!='lm_head.weight')
    model.save_pretrained(tmp_path)
    restored=Qwen2ForCausalLM.from_pretrained(tmp_path)
    assert not restored.config.tie_word_embeddings
    assert restored.lm_head.weight.data_ptr()!=restored.model.embed_tokens.weight.data_ptr()
    with torch.no_grad():assert torch.equal(model(tokens).logits,restored(tokens).logits)
    for k,v in restored.named_parameters():assert torch.equal(v,dict(model.named_parameters())[k])
