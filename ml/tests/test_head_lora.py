import torch
from transformers import Qwen2Config,Qwen2ForCausalLM
from peft import LoraConfig,get_peft_model,PeftModel

def test_head_adapter_freezes_all_base_weights_and_roundtrips(tmp_path):
 torch.manual_seed(42)
 config=Qwen2Config(vocab_size=32,hidden_size=16,intermediate_size=32,num_hidden_layers=1,num_attention_heads=2,num_key_value_heads=2,tie_word_embeddings=True)
 base=Qwen2ForCausalLM(config);base.save_pretrained(tmp_path/'base')
 original={k:v.clone() for k,v in base.state_dict().items()}
 model=get_peft_model(base,LoraConfig(r=2,lora_alpha=4,lora_dropout=0,target_modules=['lm_head'],task_type='CAUSAL_LM',ensure_weight_tying=False))
 model.eval();tokens=torch.tensor([[1,2,3,4]])
 before={n:p.detach().clone() for n,p in model.named_parameters()}
 trainable=[n for n,p in model.named_parameters() if p.requires_grad]
 assert trainable and all('lm_head.lora_' in n for n in trainable)
 optimizer=torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],lr=.01)
 model(tokens,labels=tokens).loss.backward();optimizer.step()
 changed=[n for n,p in model.named_parameters() if not torch.equal(before[n],p)]
 assert changed and all(n in trainable for n in changed)
 assert model.get_input_embeddings().weight.data_ptr()==model.get_output_embeddings().base_layer.weight.data_ptr()
 assert torch.equal(original['model.embed_tokens.weight'],model.get_input_embeddings().weight)
 model.save_pretrained(tmp_path/'adapter',save_embedding_layers=False)
 restored=PeftModel.from_pretrained(Qwen2ForCausalLM.from_pretrained(tmp_path/'base'),tmp_path/'adapter');restored.eval()
 with torch.no_grad():assert torch.equal(model(tokens).logits,restored(tokens).logits)
 from safetensors.torch import load_file
 assert all('lora_' in n for n in load_file(tmp_path/'adapter'/'adapter_model.safetensors'))
