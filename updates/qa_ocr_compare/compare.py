import json, pathlib, sys, unicodedata, re, os
from collections import Counter
base, candidate = (json.loads(pathlib.Path(x).read_text()) for x in sys.argv[1:3])
assert len(base)==len(candidate)==7
assert all(x.get('both_models') is True and 'sessions' in x and 'error' not in x for x in base+candidate)
def norm(s):
    return re.sub(r'\s+',' ',''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(c))).strip()
def entries(x):
    return [(0,e) for e in x["sessions"]]+[(i+1,e) for i,p in enumerate(x.get("panels",[])) for e in p["sessions"]]
def key(e,room=True,course=True):
    p,x=e
    out=(p,x['day'],x['start'],x['end'])
    if course:out+=(norm(x['course']),)
    if room:out+=(norm(x['room']),)
    return out
def selected(items):return {key(e) for e in items if e[1]['selected']}
def scores(a,b):
    ea,eb=entries(a),entries(b)
    akeys,bkeys={key(e) for e in ea},{key(e) for e in eb}
    aclass,bclass={key(e,False) for e in ea},{key(e,False) for e in eb}
    aslot,bslot={key(e,False,False) for e in ea},{key(e,False,False) for e in eb}
    sa,sb=selected(ea),selected(eb)
    return {
        'fixture_id':a['id'],'cohort':'Primaria' if a['id']<=2 else 'UNSA',
        'baseline_sessions':len(akeys),'candidate_sessions':len(bkeys),
        'baseline_retained_exact_course_day_start_end_room':len(akeys&bkeys),
        'candidate_added_exact_tuple':len(bkeys-akeys),'baseline_missing_exact_tuple':len(akeys-bkeys),
        'baseline_retained_course_day_start_end':len(aclass&bclass),
        'candidate_added_course_day_start_end':len(bclass-aclass),
        'baseline_missing_course_day_start_end':len(aclass-bclass),
        'baseline_retained_day_start_end':len(aslot&bslot),
        'candidate_added_day_start_end':len(bslot-aslot),'baseline_missing_day_start_end':len(aslot-bslot),
        'baseline_selected':len(sa),'candidate_selected':len(sb),
        'candidate_selected_not_selected_baseline':len(sb-sa),
        'candidate_selected_not_present_baseline':len(sb-akeys),
        'baseline_panels':len(a.get('panels',[])),'candidate_panels':len(b.get('panels',[])),
        'baseline_elapsed_ms':a['elapsed_ms'],'candidate_elapsed_ms':b['elapsed_ms'],
        'baseline_blocks_planned':a.get('blocks_planned',0),'candidate_blocks_planned':b.get('blocks_planned',0),
        'baseline_blocks_read':a.get('blocks_read',0),'candidate_blocks_read':b.get('blocks_read',0),
        'baseline_block_requests':a.get('block_requests',0),'candidate_block_requests':b.get('block_requests',0),
        'baseline_block_fallbacks':a.get('block_fallbacks',0),'candidate_block_fallbacks':b.get('block_fallbacks',0),
        'baseline_blocks_pending':a.get('blocks_pending',a.get('blocks_planned',0)-a.get('blocks_read',0)),
        'candidate_blocks_pending':b.get('blocks_pending',b.get('blocks_planned',0)-b.get('blocks_read',0)),
        'baseline_color_tiles':a.get('tiles',0),'candidate_color_tiles':b.get('tiles',0),
        'baseline_full_photo_lines':len(a.get('boxes',[])),'candidate_full_photo_lines':len(b.get('boxes',[])),
        'candidate_rectangles_read_notice':any('recuadros individualmente' in w for w in b.get('warnings',[])),
        'baseline_both_models':a.get('both_models'),'candidate_both_models':b.get('both_models'),
    }
rows=[scores(a,b) for a,b in zip(base,candidate) if a['id']==b['id']]
assert len(rows)==7
aggregates={}
for group in ('Primaria','UNSA','Total'):
    chosen=[r for r in rows if group=='Total' or r['cohort']==group]
    aggregates[group]={k:sum(r[k] for r in chosen) for k in chosen[0] if type(chosen[0][k])==int and k!='fixture_id'}
summary={'baseline_sha':'f65d53dad06bcaa6b4817d185ed122312e065421','candidate_sha':os.environ.get('GITHUB_SHA','unknown'),'previous_31512_reference':{'sha':'5eb29fd79f1c4978702504474ae15c6f50d5ce5d','workflow':51799665515,'elapsed_ms':61504,'proposals':207,'selected':106},'fixture_sha':'857cebc4e95c20805fdb3db0326db739a1c36ca4','scoring':'Comparative retention only, not verified ground-truth accuracy. No annotated truth accompanies these seven photos. No name/raw OCR data exported. Panel order used for comparable groups.','cases':rows,'aggregates':aggregates}
out=pathlib.Path('ocr-comparison/summary.json')
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(summary,indent=2))
print(json.dumps(summary))
