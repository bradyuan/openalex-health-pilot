"""Can the no-topic records be given a topic from what they already hold? Repair 1: the field named in Mexico's own text. Repair 2: majority domain of up to 5 linked papers, checked on records whose topic is known."""
import json,collections as C,urllib.parse
from get import get
O={}
def n(f):
    r=get(f'awards?filter={f}&per_page=1&select=id'); assert 'meta' in r,(f,r); return r['meta']['count']
M='start_year:2023,provenance:conahcyt_snii_ckan,primary_topic.id:null'
r=get(f'awards?filter={M}&per_page=200&sample=200&seed=20261223&select=id,display_name,description,funded_outputs_count,funding_type,funder_scheme,funder,lead_investigator,amount_usd,research_scope')['results']
O['mx_fields_in_sample']=C.Counter(x['description'].split(' in ',1)[1].split(' at ')[0] for x in r).most_common(14)
O['mx_total']=n(M); O['mx_medicina_salud']=n(M+',description.search:'+urllib.parse.quote('"Medicina y Ciencias de la Salud"'))
def works(ids):
    out={}; ids=list(ids)
    for i in range(0,len(ids),100):
        r=get('works?filter=openalex:'+'|'.join(ids[i:i+100])+'&per_page=100&select=id,primary_topic'); assert 'results' in r,r
        for w in r['results']: out[w['id'].split('/')[-1]]=((w['primary_topic'] or {}).get('domain') or {}).get('display_name')
    return out
def infer(f,extra=''):
    r=get(f'awards?filter={f}&per_page=200&sample=200&seed=20261223&select=id,primary_topic,funded_outputs')['results']
    W=works({w.split('/')[-1] for x in r for w in (x['funded_outputs'] or [])[:5]}); res=[]
    for x in r:
        d=[W.get(w.split('/')[-1]) for w in (x['funded_outputs'] or [])[:5]]; d=[z for z in d if z]
        res.append((((x['primary_topic'] or {}).get('domain') or {}).get('display_name'),C.Counter(d).most_common(1)[0][0] if d else None))
    return res
v=infer('start_year:2023,primary_topic.id:!null,funded_outputs_count:>0'); k=[(a,b) for a,b in v if b]
O['check']={'n':len(v),'inferred':len(k),'domain_right':sum(a==b for a,b in k),'health_right':sum((a=='Health Sciences')==(b=='Health Sciences') for a,b in k),'known_health':sum(a=='Health Sciences' for a,b in k),'inferred_health':sum(b=='Health Sciences' for a,b in k),'both_health':sum(a==b=='Health Sciences' for a,b in k)}
for p in ('cpsf','crossref_work_funders','capes_dri'):
    v=infer(f'start_year:2023,primary_topic.id:null,provenance:{p}'); O[p]={'n':len(v),'classified':sum(bool(b) for a,b in v),'health':sum(b=='Health Sciences' for a,b in v),'total':n(f'start_year:2023,primary_topic.id:null,provenance:{p}')}
json.dump(O,open('repair.json','w'),indent=1,ensure_ascii=False); print(json.dumps(O,ensure_ascii=False,indent=0))
