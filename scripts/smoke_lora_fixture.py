"""Offline LoRA smoke fixture: tiny random model, never a placement-quality checkpoint."""
from pathlib import Path
from transformers import Qwen2Config,Qwen2ForCausalLM,PreTrainedTokenizerFast
from tokenizers import Tokenizer,models,pre_tokenizers,trainers
out=Path('ml/outputs/random-baseline');out.mkdir(parents=True,exist_ok=True)
t=Tokenizer(models.WordLevel(unk_token='[UNK]'));t.pre_tokenizer=pre_tokenizers.Whitespace();t.train(['data/samples/pretrain.txt'],trainers.WordLevelTrainer(vocab_size=256,special_tokens=['[UNK]','[PAD]','[EOS]','[BOS]']))
tok=PreTrainedTokenizerFast(tokenizer_object=t,unk_token='[UNK]',pad_token='[PAD]',eos_token='[EOS]',bos_token='[BOS]')
tok.chat_template="{% for message in messages %}{{ message['role'] + ': ' + message['content'] + ' [EOS] ' }}{% endfor %}{% if add_generation_prompt %}{{ 'assistant: ' }}{% endif %}"
tok.save_pretrained(out)
model=Qwen2ForCausalLM(Qwen2Config(vocab_size=len(tok),hidden_size=32,intermediate_size=64,num_hidden_layers=1,num_attention_heads=4,num_key_value_heads=2,max_position_embeddings=256,bos_token_id=tok.bos_token_id,eos_token_id=tok.eos_token_id,pad_token_id=tok.pad_token_id));model.save_pretrained(out)
print('Created tiny random smoke baseline:',out)
