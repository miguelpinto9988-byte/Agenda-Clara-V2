"""Compare to manually annotated geometric session intervals, without publishing names."""
from collections import Counter
import hashlib,json,re,sys,unicodedata
from pathlib import Path
def norm(s):
 s=re.sub(r"\(\s*e\s*\)\s*$","",s,flags=re.I)
 return "".join(c for c in unicodedata.normalize("NFD",s.lower()) if c.isalnum())
def key(s):return (s['day'],s['start'],s['end'],hashlib.sha256(norm(s['course']).encode()).hexdigest())
def merged(entries):
 # The primary sheets show adjacent slots of the same course; compare
 # the combined teaching session, not an artificial split at every row.
 out=[]
 for e in sorted(entries,key=lambda e:(e['day'],norm(e['course']),e['start'],e['end'])):
  e=dict(e)
  if out and e['day']==out[-1]['day'] and norm(e['course'])==norm(out[-1]['course']) and e['start']==out[-1]['end']:
   out[-1]['end']=e['end']
  else:out.append(e)
 return out
data=json.load(open(sys.argv[1]));expected=json.load(open('updates/qa_ocr_strict/expected_hashes.json'))
result=[]
for row in data:
 raw=row['sessions'];panels=[p['sessions'] for p in row.get('panels',[])]
 if row['id'] in (2,3):
  entries=merged(raw)+[e for panel in panels for e in merged(panel)]
 else:entries=raw+[e for panel in panels for e in panel]
 truth=Counter(map(tuple,expected[str(row['id'])]));actual=Counter(map(key,entries));matched=sum((truth&actual).values())
 actual_times=Counter(k[:3] for k in actual.elements());truth_times=Counter(k[:3] for k in truth.elements())
 actual_titles=Counter(k[3] for k in actual.elements());truth_titles=Counter(k[3] for k in truth.elements())
 result.append(dict(id=row['id'],expected=sum(truth.values()),recognized=sum(actual.values()),exact=matched,extra=sum((actual-truth).values()),missing=sum((truth-actual).values()),time_matches=sum((actual_times&truth_times).values()),title_matches=sum((actual_titles&truth_titles).values()),missing_time_slots=list((truth_times-actual_times).elements()),extra_time_slots=list((actual_times-truth_times).elements()),raw=len(raw)+sum(map(len,panels))))
Path('strict-qa/truth-comparison.json').write_text(json.dumps(result,indent=2))
print('MANUAL_RECTANGLE_TRUTH',json.dumps(result,separators=(',',':')))
