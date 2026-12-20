import json,sys
from pathlib import Path
cases=[line.split("\t",1) for line in Path(sys.argv[1]).read_text().splitlines() if line]
base=[int(x) for x in Path(sys.argv[2]).read_text().splitlines() if x]
new=[int(x) for x in Path(sys.argv[3]).read_text().splitlines() if x]
assert len(cases)==len(base)==len(new)
def score(vals):
    return {
        key:sum(1 for (lab,_),pred in zip(cases,vals) if int(lab)==truth and pred==expected)
        for key,truth,expected in [("tp",1,1),("tn",0,0),("fp",0,1),("fn",1,0)]
    }
print('SEMANTIC_HOLDOUT_BASE',json.dumps(score(base)))
print('SEMANTIC_HOLDOUT_CANDIDATE',json.dumps(score(new)))
drops=[]
for (lab,message),old,where in zip(cases,base,new):
    if where!=int(lab):
        print('HOLDOUT_MISS',lab,'prior',old,'candidate',where,message)
        if old==int(lab):drops.append(message)
if drops:
    raise AssertionError("New regressions: "+str(drops))
