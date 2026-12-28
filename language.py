"""Is language why a record has no topic? Same year (2023). Countries that write in Spanish or Portuguese, then title language inside a random 200 from Spain, Portugal and Chile, then what the blank records hold as a title."""
import json,re,collections as C
from get import get
O={}
def n(f):
    r=get(f'awards?filter={f}&per_page=1&select=id'); assert 'meta' in r,(f,r); return r['meta']['count']
for c in ('ES','PT','CL','MX','BR'):
    b=f'start_year:2023,funder.country_code:{c}'; a=n(b); t=n(b+',primary_topic.id:null'); O[c]={'awards':a,'no_topic':t,'pct':round(100*t/a,1)}
EN=set('the of and in for with to on from by an using through towards'.split())
RO=set('de la el los las en del y para una un con e do da dos das na no em o os as por mediante'.split())
def lang(s):
    w=re.findall(r'\w+',s.lower()); e=sum(x in EN for x in w); r=sum(x in RO for x in w)
    return 'spanish/portuguese' if r>e else 'english' if e>r else 'unclear'
LEGAL=re.compile(r'(Orden|Resoluci[oó]n|Extracto|Real Decreto|Convocatoria)\b',re.I); T=C.Counter(); B=C.Counter(); ex=[]; skipped=0
for c in ('ES','PT','CL'):
    r=get(f'awards?filter=start_year:2023,funder.country_code:{c}&per_page=200&sample=200&seed=20261223&select=id,display_name,primary_topic')['results']
    for x in r:
        if LEGAL.match(x['display_name'] or ''): skipped+=1; continue  # legal text of the call, not a project (boilerplate.py)
        l=lang(x['display_name'] or '') if x['display_name'] else 'no title'; T[l]+=1; B[l]+=x['primary_topic'] is None
        if l.startswith('sp') and len(ex)<8: ex.append(x['display_name'])
O['title_language']={k:{'n':T[k],'no_topic':B[k]} for k in T}; O['skipped_legal_titles']=skipped; O['examples']=ex
r=get('awards?filter=start_year:2023,provenance:conahcyt_snii_ckan&per_page=200&sample=200&seed=7&select=id,display_name,description')['results']
O['mexico_200']={'title_is_level_and_name':sum(bool(re.match(r'SNII .+ — ',x['display_name'] or '')) for x in r),'description_is_english_sentence':sum((x['description'] or '').startswith('SNII appointment in ') for x in r)}
r=get('awards?filter=start_year:2023,primary_topic.id:null,provenance:capes_dri&per_page=200&sample=200&seed=20261223&select=id,display_name')['results']; O['capes_titles']=[x['display_name'] for x in r[:5]]
json.dump(O,open('language.json','w'),indent=1,ensure_ascii=False); print(json.dumps(O,ensure_ascii=False,indent=1))
