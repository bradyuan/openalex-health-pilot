"""Is the income gap only a difference in award type? Same comparison inside fellowships, and outside them."""
import json,subprocess,collections as C
from get import get
wb=json.loads(subprocess.run(['curl','-s','-m','40','https://api.worldbank.org/v2/country?format=json&per_page=400'],capture_output=True).stdout)[1]
G=C.defaultdict(list)
for c in wb:
    if c['region']['value']!='Aggregates' and c['iso2Code'] not in ('JG','XK') and c['incomeLevel']['value']!='Not classified': G[c['incomeLevel']['value']].append(c['iso2Code'])
def g(f): 
    r=get(f'awards?filter={f}&group_by=funding_type'); assert 'group_by' in r,r; return {x['key']:x['count'] for x in r['group_by']},r['meta']['count']
O={}
for k in ('High income','Upper middle income'):
    b='start_year:2023,funder.country_code:'+'|'.join(G[k]); a,ta=g(b); m,tm=g(b+',primary_topic.id:null'); f,fm=a.get('fellowship',0),m.get('fellowship',0)
    O[k]={'fellowships':f,'fellowships_no_topic_pct':round(100*fm/f,1),'everything_else':ta-f,'everything_else_no_topic_pct':round(100*(tm-fm)/(ta-f),1),'all':ta,'no_topic':tm}
json.dump(O,open('like_for_like.json','w'),indent=1);print(json.dumps(O,indent=0))
