"""Train a BPE tokenizer using ONLY a reviewed training corpus."""
import argparse
from pathlib import Path
from tokenizers import Tokenizer, models, trainers, pre_tokenizers, decoders
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--out',default='ml/outputs/tokenizer.json');p.add_argument('--vocab',type=int,default=2048);a=p.parse_args()
    tokenizer=Tokenizer(models.BPE(unk_token='[UNK]'));tokenizer.pre_tokenizer=pre_tokenizers.ByteLevel(add_prefix_space=False);tokenizer.decoder=decoders.ByteLevel()
    tokenizer.train([a.train],trainers.BpeTrainer(vocab_size=a.vocab,special_tokens=['[UNK]','[EOS]','[PAD]'],initial_alphabet=pre_tokenizers.ByteLevel.alphabet()))
    Path(a.out).parent.mkdir(parents=True,exist_ok=True);tokenizer.save(a.out)
