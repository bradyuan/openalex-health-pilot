import json,sys,urllib.request,urllib.parse,hashlib,os
B='https://api.openalex.org/'
import threading
LOCK=threading.Lock();LAST=[0]
def get(p,n=0):
    os.makedirs('raw',exist_ok=True)
    f='raw/'+hashlib.md5(p.encode()).hexdigest()+'.json'
    if os.path.exists(f): return json.load(open(f))['r']
    import subprocess,time,threading
    with LOCK:
        time.sleep(max(0,LAST[0]+0.17-time.time())); LAST[0]=time.time()
    r=json.loads(subprocess.run(['curl','-s','-m','90',B+p],capture_output=True).stdout or b'{"error":"empty"}')
    if 'Retry after' in str(r) and n<4: time.sleep(2*(n+1)); return get(p,n+1)
    if 'error' in r: return r
    json.dump({'q':p,'r':r},open(f,'w'));return r
if __name__=='__main__':
    for p in sys.argv[1:]:
        r=get(p); print('##',p)
        if 'error' in r: print(r);continue
        print(r['meta'].get('count'),r['meta'].get('cost_usd'))
        if r.get('group_by'): print([(g['key_display_name'],g['count']) for g in r['group_by'][:25]])
        for x in r.get('results',[])[:1]: x.pop('description',0);print(json.dumps(x)[:2600])
