import json, sys
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
data=[line.split("\t",1) for line in Path(sys.argv[1]).read_text().splitlines() if line]
native=[int(i) for i in Path(sys.argv[2]).read_text().splitlines() if i]
assert len(native)==len(data)
hub="MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"
torch.set_num_threads(2)
tok=AutoTokenizer.from_pretrained(hub,trust_remote_code=False)
model=AutoModelForSequenceClassification.from_pretrained(hub,trust_remote_code=False,use_safetensors=True).eval()
labels={v.lower():int(k) for k,v in model.config.id2label.items()}
entail=labels["entailment"]
hyp="El mensaje afirma que hay una acción pendiente concreta que alguien debe realizar."
pred=[]
with torch.no_grad():
 for i in range(0,len(data),4):
  batch=[p[1] for p in data[i:i+4]]
  result=model(**tok(batch,[hyp]*len(batch),return_tensors="pt",padding=True,truncation=True,max_length=192))
  pred.extend((torch.softmax(result.logits,dim=-1)[:,entail]>=.70).long().tolist())
def score(xs):
 return {k:sum(1 for (n,_),v in zip(data,xs) if int(n)==target and v==got) for k,target,got in [("tp",1,1),("tn",0,0),("fp",0,1),("fn",1,0)]}
print("SEMANTIC_AGENDA",json.dumps(score(native)))
print("SEMANTIC_MODEL",json.dumps(score(pred)))
for i,((label,text),a,b) in enumerate(zip(data,native,pred),1):
 if int(label)!=a or int(label)!=b: print(i,label,a,b,text)
