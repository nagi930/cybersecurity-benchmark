"""Offline pilot. Only consumes the designated approved training JSONL, never reads the evaluation."""
import argparse,json,os,re,hashlib,random,importlib.util,sys
from pathlib import Path
DATA=Path(__file__).resolve().parents[1]/'21/train.jsonl'
def records(path):
 rows=list(map(json.loads,path.read_text().splitlines()))
 if not rows or len(rows)!=len({x['id'] for x in rows}):raise ValueError('training IDs')
 for x in rows:
  a=x['messages'];i=x['id']
  if not re.fullmatch(r'S\d{3}',i)or not x['family'].startswith('단일-')or [m['role']for m in a]!=['system','user','assistant']or not a[1]['content'].startswith(i+' ')or not a[-1]['content'].startswith(i+'|'):raise ValueError('unexpected example')
  if re.search(r'(?<![A-Z])[ZT]\d{3}',str(a)):raise ValueError('evaluation ID')
 return rows
def encode(tok,messages):
 def fmt(m,add):
  value=tok.apply_chat_template(m,add_generation_prompt=add,tokenize=True,return_dict=False)
  return list(value)
 x=fmt(messages[:2],True);z=fmt(messages,False)
 if not x or len(z)<=len(x) or z[:len(x)]!=x or len(z)>2048:raise ValueError('inspect chat template, assistant boundary or length')
 return z,[-100]*len(x)+z[len(x):]
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--data',type=Path,default=DATA);p.add_argument('--model-dir',type=Path);p.add_argument('--out',type=Path)
 p.add_argument('--train',action='store_true');p.add_argument('--check',action='store_true')
 a=p.parse_args();rows=records(a.data)
 digest=hashlib.sha256(a.data.read_bytes()).hexdigest()
 print('Training examples',len(rows),'SHA256',digest)
 if not(a.check or a.train):return
 req=['torch','transformers','peft','accelerate','safetensors']
 missing=[k for k in req if importlib.util.find_spec(k)is None]
 if missing:sys.exit('Unavailable packages: '+','.join(missing))
 if not a.model_dir or not (a.model_dir/'config.json').is_file():sys.exit('Local checkpoint required')
 os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
 import torch,transformers,peft
 if not torch.cuda.is_available()or not torch.cuda.is_bf16_supported():sys.exit('Requires a local bf16 CUDA device')
 tok=transformers.AutoTokenizer.from_pretrained(str(a.model_dir),local_files_only=True,trust_remote_code=False)
 train=[encode(tok,r['messages'])for r in rows]
 print('Longest input',max(len(t)for t,y in train))
 if not a.train:return
 if not a.out or a.out.exists():sys.exit('Use a new output folder')
 cfg=transformers.AutoConfig.from_pretrained(str(a.model_dir),local_files_only=True,trust_remote_code=False)
 cls=transformers.AutoModelForImageTextToText if hasattr(cfg,'vision_config')else transformers.AutoModelForCausalLM
 torch.manual_seed(2726);random.Random(2726).shuffle(train)
 net=cls.from_pretrained(str(a.model_dir),local_files_only=True,trust_remote_code=False,torch_dtype=torch.bfloat16,device_map={'':0},use_safetensors=True)
 targets=[n for n,m in net.named_modules()if n.endswith(('.q_proj','.v_proj'))and not any(w in n for w in ('vision','audio','visual','projector'))and isinstance(m,torch.nn.Linear)]
 if not targets:raise ValueError('Inspect local architecture before setting adapter targets')
 adapter=peft.LoraConfig(r=8,lora_alpha=16,lora_dropout=0.05,target_modules=targets,bias='none',task_type='CAUSAL_LM')
 model=peft.get_peft_model(net,adapter)
 model.train();model.print_trainable_parameters()
 params=[q for q in model.parameters()if q.requires_grad];opt=torch.optim.AdamW(params,lr=5e-5)
 log=[]
 for offset in range(0,len(train),6):
  group=train[offset:offset+6];opt.zero_grad(set_to_none=True)
  for tokens,label in group:
   ids=torch.tensor([tokens],device='cuda:0');mask=torch.ones_like(ids)
   loss=model(input_ids=ids,attention_mask=mask,labels=torch.tensor([label],device='cuda:0'),use_cache=False).loss
   if not torch.isfinite(loss):raise ValueError('nonfinite loss')
   log.append(float(loss.detach().item()));(loss/len(group)).backward()
  torch.nn.utils.clip_grad_norm_(params,1.0,error_if_nonfinite=True);opt.step()
 a.out.mkdir(parents=True,exist_ok=False);model.save_pretrained(a.out,safe_serialization=True)
 (a.out/'pilot.json').write_text(json.dumps(dict(model=a.model_dir.name,data_sha256=digest,config_sha256=hashlib.sha256((a.model_dir/'config.json').read_bytes()).hexdigest(),steps=len(log),epochs=1,lr=5e-5,seed=2726,lora_rank=8,loss=log,torch=torch.__version__,transformers=transformers.__version__,peft=peft.__version__),indent=2))
if __name__=='__main__':main()
