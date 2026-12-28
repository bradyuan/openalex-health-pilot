"""Are Spain's call-titled records the same grants that aei_finder lists under their real titles? Match on institution and exact amount, against a shuffled baseline."""
import json,collections as C
from get import get
O={}
S='select=id,display_name,amount,amount_usd,currency,institution_awarded,primary_topic,funder_award_id'
def allof(p,extra=''):
    out=[]
    for pg in range(1,51):
        r=get(f'awards?filter=start_year:2023,provenance:{p}{extra}&per_page=200&page={pg}&{S}'); assert 'results' in r,r
        out+=r['results']
        if len(r['results'])<200: return out
a=allof('bdns_aei'); b=allof('aei_finder')
def inst(x):
    i=x.get('institution_awarded'); i=i[0] if isinstance(i,list) and i else i
    return (i or {}).get('id') if isinstance(i,dict) else i
O['bdns']=len(a);O['finder']=len(b);O['bdns_amt']=sum(bool(x['amount']) for x in a);O['finder_amt']=sum(bool(x['amount']) for x in b);O['bdns_inst']=sum(bool(inst(x)) for x in a);O['finder_inst']=sum(bool(inst(x)) for x in b)
K=lambda x:(inst(x),round(x['amount'] or 0,2))
A=C.Counter(K(x) for x in a if x['amount'] and inst(x)); B=C.Counter(K(x) for x in b if x['amount'] and inst(x))
O['matched_one_to_one']=sum((A&B).values()); O['finder_usable']=sum(B.values()); O['bdns_usable']=sum(A.values())
ia=sorted({k[0] for k in B}); sh={i:ia[(j+1)%len(ia)] for j,i in enumerate(ia)}
O['matched_with_institutions_shuffled']=sum((A&C.Counter({(sh[i],m):n for (i,m),n in B.items()})).values())
O['finder_health']=sum((((x['primary_topic'] or {}).get('domain') or {}).get('display_name'))=='Health Sciences' for x in b)
O['usd_bdns']=sum(x['amount_usd'] or 0 for x in a);O['usd_finder']=sum(x['amount_usd'] or 0 for x in b)
json.dump(O,open('twice.json','w'),indent=1,ensure_ascii=False);print(json.dumps(O,ensure_ascii=False))
