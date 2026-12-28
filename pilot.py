"""Pilot: how far can OpenAlex award records measure health funding today? Keyless: exact group counts, top-200 by amount, seeded random samples."""
import json,subprocess,statistics as st,collections as C,random
from get import get
H='primary_topic.domain.id:4,start_year:2023'; O={}
S='&select=id,display_name,funder_award_id,funder,amount_usd,provenance,parent_awards,start_date,end_date'
def n(f): 
    r=get(f'awards?filter={f}&per_page=1&select=id'); assert 'meta' in r,(f,r); return r['meta']['count']
# A coverage
O['all_awards_2023']=n('start_year:2023'); O['health']=n(H); O['no_topic']=n('start_year:2023,primary_topic.id:null')
O['health_amount_missing']=n(H+',amount_usd:null'); O['health_country_known']=n(H+',has_recipient_country:true'); O['health_inst_country_missing']=n(H+',institution_awarded.country_code:null')
O['subaward_records']=n(H+',provenance:usaspending_subaward')
O['not_research']=n(H+',research_scope.is_research:false')
# income groups
wb=json.loads(subprocess.run(['curl','-s','-m','40','https://api.worldbank.org/v2/country?format=json&per_page=400'],capture_output=True).stdout)[1]
G=C.defaultdict(list)
for c in wb:
    if c['region']['value']!='Aggregates' and c['iso2Code'] not in ('JG','XK'): G[c['incomeLevel']['value']].append(c['iso2Code'])
O['income']={}
for g,cs in G.items():
    if g=='Not classified': continue
    O['income'][g]={'countries':len(cs),'awards_to_institutions_there':n(H+',institution_awarded.country_code:'+'|'.join(cs)),'awards_recipient_country':n(H+',recipient_countries.country_code:'+'|'.join(cs))}
# B sub-awards vs parents
def parents(ids):
    out={}; ids=list(ids)
    for i in range(0,len(ids),50):
        r=get('awards?filter=id:'+'|'.join(x.split('/')[-1] for x in ids[i:i+50])+'&per_page=200'+S); assert 'results' in r,r
        for x in r['results']: out[x['id']]=x
    return out
for name,q in (('top200','&sort=amount_usd:desc'),('random200','&sample=200&seed=20261223')):
    r=get(f'awards?filter={H},provenance:usaspending_subaward&per_page=200{q}{S}')['results']
    P=parents({p['id'] for x in r for p in x['parent_awards'] if p.get('id')})
    k=[(x,P[p['id']]) for x in r for p in x['parent_awards'][:1] if p.get('id') in P]
    k=[(a,b) for a,b in k if a['amount_usd'] and b['amount_usd']]
    ov=[(a,b) for a,b in k if a['amount_usd']>b['amount_usd']]
    O['sub_'+name]={'n':len(r),'comparable':len(k),'larger_than_parent':len(ov),'parents_starting_2023':sum((b['start_date'] or '')[:4]=='2023' for a,b in k),'worst':[(a['id'],a['funder_award_id'],a['amount_usd'],b['id'],b['amount_usd']) for a,b in sorted(ov,key=lambda t:-t[0]['amount_usd'])[:6]]}
# C NIH amount against NIH RePORTER
r=get(f'awards?filter={H},provenance:nih_exporter&per_page=200&sample=200&seed=20261223{S}')['results']
A={x['funder_award_id'].upper():x for x in r}
Y=C.defaultdict(lambda:C.defaultdict(float)); import re; b=[z for z in A if re.fullmatch(r'[A-Z0-9]{3}[A-Z]{2}\d{6}',z)]
for i in range(0,len(b),50):
    d=json.dumps({'criteria':{'project_nums':b[i:i+50]},'include_fields':['ProjectNum','AwardAmount','FiscalYear','CoreProjectNum','ProjectStartDate','SubprojectId'],'limit':500})
    j=json.loads(subprocess.run(['curl','-s','-m','60','-X','POST','https://api.reporter.nih.gov/v2/projects/search','-H','Content-Type: application/json','-d',d],capture_output=True).stdout)
    assert isinstance(j,dict),(j,b[i:i+3])
    assert j['meta']['total']<=500,j['meta']
    for z in j['results']:
        if not z.get('subproject_id'): Y[z['core_project_num']][z['fiscal_year']]+=z['award_amount'] or 0
rows=[(c,A[c]['amount_usd'],sum(Y[c].values()),max(Y[c].values()),dict(Y[c]),A[c]['id']) for c in A if c in Y and A[c]['amount_usd']]
lab=C.Counter(); 
for c,a,t,m,y,i in rows:
    vs=list(y.values()); lab['one year on record' if len(vs)==1 and abs(a-t)<2 else 'one year on record, differs' if len(vs)==1 else 'equals all-year total' if abs(a-t)<2 else 'equals one single year' if any(abs(a-v)<2 for v in vs) else 'neither']+=1
O['nih']={'sampled':len(r),'grant_numbers':len(b),'matched':len(rows),'labels':dict(lab),'openalex_sum':sum(x[1] for x in rows),'reporter_total':sum(x[2] for x in rows),'examples':rows[:6],'neither':[x for x in rows if abs(x[1]-x[2])>=2][:8]}
json.dump(O,open('pilot.json','w'),indent=1); print(json.dumps(O,indent=0)[:7000])
