"""Are the holes in the 2023 records spread evenly? By the funder's country income group (World Bank)."""
import json,subprocess,collections as C
from get import get
wb=json.loads(subprocess.run(['curl','-s','-m','40','https://api.worldbank.org/v2/country?format=json&per_page=400'],capture_output=True).stdout)[1]
G=C.defaultdict(list)
for c in wb:
    if c['region']['value']!='Aggregates' and c['iso2Code'] not in ('JG','XK') and c['incomeLevel']['value']!='Not classified': G[c['incomeLevel']['value']].append(c['iso2Code'])
def n(f):
    r=get(f'awards?filter={f}&per_page=1&select=id'); assert 'meta' in r,(f,r); return r['meta']['count']
O={}
def row(k,cs):
    b='start_year:2023,funder.country_code:'+cs; h=b+',primary_topic.domain.id:4'
    a=n(b); t=n(b+',primary_topic.id:null'); hh=n(h); m=n(h+',amount_usd:null')
    O[k]={'awards':a,'no_topic':t,'no_topic_pct':round(100*t/a,1) if a else None,'health':hh,'health_no_amount':m,'health_no_amount_pct':round(100*m/hh,1) if hh else None}
for g,cs in G.items(): row(g,'|'.join(cs))
for c in 'US GB JP CA DE CN BR MX IN ZA CL AR'.split(): row(c,c)
LI='|'.join(G['Low income']);H='primary_topic.domain.id:4,start_year:2023'
O['low_income_recipients']={'by_institution':n(H+',institution_awarded.country_code:'+LI),'by_recipient_country':n(H+',recipient_countries.country_code:'+LI),'both':n(H+',institution_awarded.country_code:'+LI+',recipient_countries.country_code:'+LI)}
r=get(f'awards?filter={H},recipient_countries.country_code:{LI}&group_by=funder.id')['group_by']; O['who_funds_low_income']=[(x['key_display_name'],x['count']) for x in r[:10]]
O['health_by_year']={y:{'n':n(f'primary_topic.domain.id:4,start_year:{y}'),'no_amount':n(f'primary_topic.domain.id:4,start_year:{y},amount_usd:null')} for y in range(2015,2026)}
json.dump(O,open('equity.json','w'),indent=1)
for k,v in O.items(): print(k,v)
