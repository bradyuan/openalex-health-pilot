"""Spain's bdns_aei records: the title is often the legal text of the call, not the project. What topic do they get?"""
import json,re,collections as C
from get import get
O={}
def n(f):
    r=get(f'awards?filter={f}&per_page=1&select=id'); assert 'meta' in r,(f,r); return r['meta']['count']
P='start_year:2023,provenance:bdns_aei'
O['records']=n(P); O['with_topic']=n(P+',primary_topic.id:!null'); O['health']=n(P+',primary_topic.domain.id:4')
r=get(f'awards?filter={P}&per_page=200&sample=200&seed=20261223&select=id,display_name,description,primary_topic,institution_awarded,amount_usd,funded_outputs_count')['results']
leg=[x for x in r if re.match(r'(Orden|Resoluci[oó]n|Extracto|Real Decreto|Convocatoria)\b',x['display_name'] or '',re.I)]
O['sample']=len(r); O['legal_text_title']=len(leg); O['legal_with_topic']=sum(x['primary_topic'] is not None for x in leg); O['legal_with_linked_works']=sum((x['funded_outputs_count'] or 0)>0 for x in leg); O['legal_has_description']=sum(bool(x['description']) for x in leg)
O['distinct_titles']=len({x['display_name'] for x in leg})
D=C.defaultdict(C.Counter)
for x in leg: D[x['display_name']][(x['primary_topic'] or {}).get('display_name')]+=1
O['titles']=[{'title':t[:170],'n':sum(c.values()),'topics':c.most_common(4)} for t,c in sorted(D.items(),key=lambda z:-sum(z[1].values()))[:8]]
O['domains']=C.Counter(((x['primary_topic'] or {}).get('domain') or {}).get('display_name') for x in leg).most_common()
F2='start_year:2023,provenance:aei_finder'; O['same_agency_real_titles']={'records':n(F2),'health':n(F2+',primary_topic.domain.id:4')}; O['spain_all']=n('start_year:2023,funder.country_code:ES')
O['by_topic']=[(g['key_display_name'],g['count']) for g in get(f'awards?filter={P}&group_by=primary_topic.id').get('group_by',[])[:8]]
O['example_descriptions']=[(x['description'] or '')[:250] for x in leg[:3]]
O['example_ids']=[x['id'] for x in leg[:3]]
json.dump(O,open('boilerplate.json','w'),indent=1,ensure_ascii=False); print(O['same_agency_real_titles'],O['spain_all'],O['records'],O['health'])
