"""Head-only (default) or LoRA supervised fine-tuning with assistant-only loss and a held-out evaluation.
No production checkpoint is included. Run `python -m ml.track_b.train --help`.
"""
import argparse, json, math, random
from pathlib import Path
import torch
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, AutoModelForCausalLM
from .freeze import freeze_except_output_head

def examples(path, tokenizer, max_length, limit=0):
    rows=[]
    for line in Path(path).read_text(encoding='utf-8-sig').split('\n'):
        if not line.strip():continue
        row=json.loads(line);messages=row['messages']
        if not row.get('reviewed'): raise ValueError('Only reviewed examples may be trained.')
        for i,m in enumerate(messages):
            if m['role']!='assistant':continue
            prefix=tokenizer.apply_chat_template(messages[:i],tokenize=True,add_generation_prompt=True)
            full=tokenizer.apply_chat_template(messages[:i+1],tokenize=True,add_generation_prompt=False)
            if full[:len(prefix)]!=prefix: raise ValueError('Chat template prefix mismatch; use a compatible instruction model.')
            if len(full)>max_length:raise ValueError(f'{row.get("id","row")}: {len(full)} tokens exceed context {max_length}; shorten or split the example rather than silently truncate targets.')
            ids=full[:max_length];labels=([-100]*len(prefix)+full[len(prefix):])[:max_length]
            if not any(x!=-100 for x in labels):continue
            rows.append({'input_ids':ids,'labels':labels})
            if limit and len(rows)>=limit:return rows
    if not rows:raise ValueError(f'No trainable assistant tokens in {path}')
    return rows

def collate(rows,pad):
    width=max(len(r['input_ids']) for r in rows)
    return {k:torch.tensor([r[k]+[pad if k=='input_ids' else -100]*(width-len(r[k])) for r in rows]) for k in ('input_ids','labels')}|{'attention_mask':torch.tensor([[1]*len(r['input_ids'])+[0]*(width-len(r['input_ids'])) for r in rows])}

def main(a):
    if a.mode=='head-only' and (a.qlora or a.gradient_checkpointing):
        raise ValueError('Head-only mode does not use QLoRA or gradient checkpointing. Omit these flags.')
    if a.mode=='head-lora' and a.gradient_checkpointing:
        raise ValueError('Head LoRA uses a frozen backbone; omit gradient checkpointing.')
    random.seed(a.seed);torch.manual_seed(a.seed)
    device=('cuda' if torch.cuda.is_available() else 'cpu') if a.device=='auto' else a.device
    if device=='cuda':
        if not torch.cuda.is_available():raise ValueError('CUDA is unavailable. Use the .gpuvenv environment or --device cpu without --qlora.')
        torch.cuda.reset_peak_memory_stats()
    tokenizer=AutoTokenizer.from_pretrained(a.model,revision=a.revision,trust_remote_code=False)
    tokenizer.pad_token=tokenizer.pad_token or tokenizer.eos_token
    if not tokenizer.chat_template:raise ValueError('Select an instruction model with a chat template.')
    train=examples(Path(a.data)/'train.jsonl',tokenizer,a.context,a.max_train_examples)
    valid=examples(Path(a.data)/'validation.jsonl',tokenizer,a.context,a.max_valid_examples)
    options={}
    if a.qlora:
        if device!='cuda':raise ValueError('QLoRA requires a compatible CUDA GPU and bitsandbytes installed separately.')
        from transformers import BitsAndBytesConfig
        options={'quantization_config':BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_compute_dtype=torch.bfloat16,bnb_4bit_use_double_quant=True),'device_map':{'':0},'torch_dtype':torch.bfloat16,'low_cpu_mem_usage':True}
    model=AutoModelForCausalLM.from_pretrained(a.model,revision=a.revision,trust_remote_code=False,**options)
    if a.qlora:
        from peft import prepare_model_for_kbit_training
        model=prepare_model_for_kbit_training(model,use_gradient_checkpointing=a.gradient_checkpointing)
    else:model=model.to(device)
    if a.mode=='head-only':
        parameter_report=freeze_except_output_head(model)
    else:
        from peft import LoraConfig, get_peft_model
        model=get_peft_model(model,LoraConfig(r=a.rank,lora_alpha=2*a.rank,lora_dropout=.05,target_modules=['lm_head'] if a.mode=='head-lora' else ['q_proj','v_proj'],task_type='CAUSAL_LM',ensure_weight_tying=False))
        if a.mode=='head-lora':
            assert all('lm_head.lora_' in n for n,p in model.named_parameters() if p.requires_grad)
        parameter_report={'trainable_names':[n for n,p in model.named_parameters() if p.requires_grad],'trainable_parameters':sum(p.numel() for p in model.parameters() if p.requires_grad),'total_parameters':sum(p.numel() for p in model.parameters())}
    model.config.use_cache=False
    print(parameter_report,flush=True)
    if a.gradient_checkpointing:
        model.enable_input_require_grads()
        model.gradient_checkpointing_enable()
        model.config.use_cache=False
    optimizer=torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],lr=a.lr)
    loader=DataLoader(train,batch_size=a.batch,shuffle=True,collate_fn=lambda r:collate(r,tokenizer.pad_token_id))
    validation=DataLoader(valid,batch_size=a.batch,collate_fn=lambda r:collate(r,tokenizer.pad_token_id))
    def evaluate():
        model.eval();total=count=0
        with torch.no_grad():
            for batch in validation:
                batch={k:v.to(device) for k,v in batch.items()};n=(batch['labels'][:,1:]!=-100).sum().item()
                loss=model(**batch).loss;total+=loss.item()*n;count+=n
        if not count:raise ValueError('Validation has no supervised next-token targets.')
        return total/count
    baseline=evaluate();metrics=[];best=math.inf
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    for epoch in range(a.epochs):
        if a.mode in ('head-only','head-lora'):
            model.eval();model.get_output_embeddings().train()
        else:model.train()
        optimizer.zero_grad()
        for step,batch in enumerate(loader):
            # Normalize the final partial accumulation group correctly.
            group_start=(step//a.accumulation)*a.accumulation
            group_size=min(a.accumulation,len(loader)-group_start)
            loss=model(**{k:v.to(device) for k,v in batch.items()}).loss/group_size
            if not torch.isfinite(loss):raise RuntimeError('Non-finite training loss')
            loss.backward()
            if (step+1)%a.accumulation==0 or step+1==len(loader):
                torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);optimizer.step();optimizer.zero_grad()
        loss=evaluate();metrics.append({'epoch':epoch+1,'validation_loss':loss,'perplexity':math.exp(min(loss,30))})
        print(metrics[-1])
        if loss<best:
            best=loss
            if a.mode=='head-lora':model.save_pretrained(out,save_embedding_layers=False)
            else:model.save_pretrained(out)
            tokenizer.save_pretrained(out)
    (out/'metrics.json').write_text(json.dumps({'config':vars(a),'device':device,'peak_gpu_allocated_mib':torch.cuda.max_memory_allocated()/2**20 if device=='cuda' else None,'peak_gpu_reserved_mib':torch.cuda.max_memory_reserved()/2**20 if device=='cuda' else None,'train_examples':len(train),'validation_examples':len(valid),'parameters':parameter_report,'checkpoint_type':'full-model' if a.mode=='head-only' else 'peft-adapter','base_validation_loss':baseline,'epochs':metrics,'note':'Loss is not a substitute for held-out human rubric review.'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['head-only','head-lora','lora'],default='head-only');p.add_argument('--rank',type=int,default=4);p.add_argument('--max-train-examples',type=int,default=0);p.add_argument('--max-valid-examples',type=int,default=0);p.add_argument('--device',choices=['auto','cpu','cuda'],default='auto');p.add_argument('--model',default='Qwen/Qwen2.5-1.5B-Instruct');p.add_argument('--revision',default='main');p.add_argument('--data',default='ml/data/placement');p.add_argument('--out',default='ml/outputs/qwen-head-only');p.add_argument('--epochs',type=int,default=2);p.add_argument('--batch',type=int,default=1);p.add_argument('--context',type=int,default=512);p.add_argument('--lr',type=float,default=2e-4);p.add_argument('--seed',type=int,default=42);p.add_argument('--qlora',action='store_true');p.add_argument('--gradient-checkpointing',action='store_true');p.add_argument('--accumulation',type=int,default=1);a=p.parse_args();
    if min(a.rank,a.accumulation,a.batch,a.epochs,a.context)<1 or min(a.max_train_examples,a.max_valid_examples)<0:p.error('accumulation, batch, epochs and context must be positive')
    main(a)
