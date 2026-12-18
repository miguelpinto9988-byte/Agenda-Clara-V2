import hashlib,json,pathlib,sys

def signature(rec):
    def entries(items):
        return [(e["course"],e["day"],e["start"],e["end"],e["selected"]) for e in items]
    return [entries(rec["sessions"]),[(p["label"],entries(p["sessions"])) for p in rec.get("panels",[])]]
def dig(x):
    return hashlib.sha256(json.dumps(signature(x),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
if len(sys.argv)>1:
    print(json.dumps([dig(x) for x in json.load(open(sys.argv[1]))]))
    sys.exit()
expected=json.loads(pathlib.Path('baseline-signatures.json').read_text())
ind=pathlib.Path('ocr-results/independent.json')
reg=pathlib.Path('ocr-results/regression.json')
public=json.loads(ind.read_text())
originals=json.loads(reg.read_text())
# The QA branch already supplies the original fixtures for regression testing.
# Never upload names, raw OCR or original input files from this promotion.
reg.unlink()
assert len(public)==12 and len(originals)==7
cases=public+originals
assert all(x.get('both_models')==True for x in cases),[(x['id'],x.get('both_models'),x.get('error')) for x in cases]
assert [dig(x) for x in originals]==expected, 'Original user photos changed'
scores={}
for x in public:
    if x['id']<8: continue
    scores[x['id']]={'correct':x['public_correct'],'expected':x['public_expected'],'selected':x['public_selected'],'wrong_selected':x['public_selected_wrong'],'total':x['public_total'],'elapsed_ms':x['elapsed_ms']}
floor={8:12,9:4,10:17,11:11,12:12}
assert all(scores[i]['correct']>=v and scores[i]['wrong_selected']==0 for i,v in floor.items()),scores
assert scores[12]['correct']==12 and scores[12]['total']==12 and scores[12]['selected']==0,scores[12]
summary={'both_models':sum(x.get('both_models',False) for x in cases),'original_signatures_matched':len(originals),'public_scores':scores}
pathlib.Path('ocr-results/promotion-summary.json').write_text(json.dumps(summary,indent=2))
# The exported result contains numerical data only for this promotion.
ind.unlink()
print(json.dumps(summary,indent=2))
