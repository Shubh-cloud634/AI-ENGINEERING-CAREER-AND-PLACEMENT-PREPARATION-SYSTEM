"""Reload real quantized Qwen adapter and stress an exact 256-token step."""
import json,torch
from pathlib import Path
from transformers import AutoModelForCausalLM,AutoTokenizer,BitsAndBytesConfig
from peft import PeftModel,prepare_model_for_kbit_training
assert torch.cuda.is_available()
torch.cuda.reset_peak_memory_stats()
base='ml/models/qwen-1.5b';adapter='ml/outputs/qwen-laptop-stability'
model=AutoModelForCausalLM.from_pretrained(base,quantization_config=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.bfloat16),device_map={'':0},torch_dtype=torch.bfloat16,local_files_only=True)
model=prepare_model_for_kbit_training(model,use_gradient_checkpointing=False)
model=PeftModel.from_pretrained(model,adapter,is_trainable=True);model.config.use_cache=False;model.eval()
tok=AutoTokenizer.from_pretrained(base,local_files_only=True)
seq=tok('Explain Python functions, SQL joins, testing and clear interview communication. ',add_special_tokens=False)['input_ids']
ids=torch.tensor([(seq*30)[:256]],device='cuda');assert ids.shape==(1,256)
labels=ids.clone();labels[:,:128]=-100
trainable=[(n,p) for n,p in model.named_parameters() if p.requires_grad]
assert trainable and all('lm_head.lora_' in n for n,p in trainable)
before={n:p.detach().clone() for n,p in trainable}
embedding_before=model.get_input_embeddings().weight[:64].detach().clone()
opt=torch.optim.AdamW([p for _,p in trainable],lr=1e-4)
loss=model(input_ids=ids,labels=labels).loss;assert torch.isfinite(loss);loss.backward()
assert all(p.grad is None for n,p in model.named_parameters() if not p.requires_grad)
opt.step();opt.zero_grad()
assert any(not torch.equal(before[n],p) for n,p in trainable)
assert torch.equal(embedding_before,model.get_input_embeddings().weight[:64])
result={'device':torch.cuda.get_device_name(0),'sequence_length':256,'supervised_tokens':128,'loss':loss.item(),'reloaded_adapter':True,'only_head_lora_trainable':True,'frozen_parameters_have_no_gradients':True,'sampled_embedding_rows_unchanged':True,'adapter_updated':True,'peak_gpu_allocated_mib':torch.cuda.max_memory_allocated()/2**20,'peak_gpu_reserved_mib':torch.cuda.max_memory_reserved()/2**20,'note':'Synthetic stress step only; weights from this step are not saved or promoted.'}
Path('docs/gpu-stress-result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
