"""Records with no topic in 2023: what do they hold that could classify them? Seeded random 200 per source."""
import json,collections as C
from get import get
O={}
for p in ('conahcyt_snii_ckan','cpsf','capes_dri','crossref_work_funders'):
    r=get(f'awards?filter=start_year:2023,primary_topic.id:null,provenance:{p}&per_page=200&sample=200&seed=20261223&select=id,display_name,description,funded_outputs_count,funding_type,funder_scheme,funder,lead_investigator,amount_usd,research_scope')['results']
    li=lambda x:x.get('lead_investigator') or {}
    O[p]={'n':len(r),'funder':C.Counter(x['funder']['display_name'] for x in r).most_common(2),'type':C.Counter(str(x['funding_type']) for x in r).most_common(3),'scheme':C.Counter(str(x['funder_scheme']) for x in r).most_common(3),
     'has_title':sum(bool(x['display_name']) for x in r),'distinct_titles':len({x['display_name'] for x in r}),'has_description':sum(bool(x['description']) for x in r),'has_outputs':sum((x['funded_outputs_count'] or 0)>0 for x in r),'lead_named':sum(bool(li(x).get('family_name')) for x in r),'lead_linked_to_author':sum(bool(li(x).get('author')) for x in r),'has_amount':sum(bool(x['amount_usd']) for x in r),
     }
# are the no-topic records mostly people-support, and what does the gap look like without them?
for g in ('MX','BR','CN'): O['types_'+g]=[(x['key'],x['count']) for x in get(f'awards?filter=start_year:2023,primary_topic.id:null,funder.country_code:{g}&group_by=provenance')['group_by'][:5]]
json.dump(O,open('why.json','w'),indent=1,ensure_ascii=False)
for k,v in O.items(): print(k,json.dumps(v,ensure_ascii=False)[:1300])
