import argparse, csv, time, hashlib, uuid, json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlsplit, urlunsplit, quote

def get(url):
    for attempt in range(3):
        try:
            req=Request(url,headers={'User-Agent':'Deryabino-Link-Audit/1.0','Accept-Encoding':'identity'})
            try: r=urlopen(req,timeout=25)
            except HTTPError as e: r=e
            with r:
                code=r.code
                body=r.read(262144)
                result=dict(http_status=code,final_url=r.geturl(),content_type=r.headers.get('Content-Type',''),sample_bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),error='')
            if code in (429,500,502,503,504) and attempt<2:
                time.sleep(10*(attempt+1)); continue
            return result
        except Exception as e:
            if attempt==2: return dict(http_status='',final_url=url,content_type='',sample_bytes=0,sha256='',error=str(e))
            time.sleep(3*(attempt+1))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--base',required=True,help='Actual public site URL, including https://')
    p.add_argument('--input',default='link_issues.csv')
    p.add_argument('--out',default='live_link_audit')
    p.add_argument('--delay',type=float,default=1.0)
    a=p.parse_args()
    base=a.base.rstrip('/')
    if urlsplit(base).scheme not in ('http','https'): p.error('Base must start with http:// or https://')
    out=Path(a.out); out.mkdir(exist_ok=True,parents=True)
    root=get(base+'/')
    if root['error'] or not root['http_status'] or int(root['http_status'])>=400:
        raise SystemExit('Homepage unavailable. Check --base. '+str(root))
    controls=[]
    token='__link_audit_missing_'+uuid.uuid4().hex
    for suffix in ('.html','.jpg','/'):
        time.sleep(a.delay)
        controls.append(get(base+'/'+token+suffix))
    (out/'controls.json').write_text(json.dumps({'base':base,'homepage':root,'missing_controls':controls},ensure_ascii=False,indent=2),encoding='utf-8')
    bad_hashes={r['sha256'] for r in controls if r['sha256']}
    with open(a.input,encoding='utf-8-sig',newline='') as f:
        sample=f.read(8192); f.seek(0)
        sep=';' if sample.splitlines()[0].count(';')>sample.splitlines()[0].count(',') else ','
        rows=list(csv.DictReader(f,delimiter=sep))
    targets={}
    for r in rows:
        t=r.get('target','')
        if not t: continue
        if r.get('status')=='directory_needs_server_check': t=t.rstrip('/')+'/'
        targets[t]=targets.get(t,0)+1
    dest=out/'live_targets.csv'
    fields=['base','target','occurrences','url','classification','http_status','final_url','content_type','sample_bytes','sha256','error']
    done=set()
    if dest.exists():
        with dest.open(encoding='utf-8-sig',newline='') as f:
            old=list(csv.DictReader(f,delimiter=';'))
        if any(r.get('base')!=base for r in old): raise SystemExit('Different base in existing output; use another --out')
        done={r['target'] for r in old if r['classification'] not in ('request_error','server_or_rate_error')}
    exists=dest.exists() and dest.stat().st_size>0
    with dest.open('a',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fields,delimiter=';')
        if not exists: w.writeheader()
        for i,(t,n) in enumerate(targets.items(),1):
            if t in done: continue
            url=base+'/'+quote(t.lstrip('/'),safe='/%:@!$&\'()*+,;=-._~')
            time.sleep(max(0.5,a.delay))
            r=get(url); code=r['http_status']; typ=r['content_type'].lower()
            if r['error']: cl='request_error'
            elif code in (404,410): cl='missing_http'
            elif code==429 or code>=500: cl='server_or_rate_error'
            elif code in (401,403): cl='access_denied'
            elif not 200<=code<300: cl='needs_review'
            elif r['sha256'] in bad_hashes: cl='possible_soft_404'
            elif r['final_url']!=url: cl='redirect_needs_review'
            elif t.lower().endswith(('.jpg','.jpeg','.png','.gif','.ico','.webp')) and not typ.startswith('image/'): cl='unexpected_content_type'
            else: cl='available_candidate'
            w.writerow(dict(base=base,target=t,occurrences=n,url=url,classification=cl,**r)); f.flush()
            print(f'[{i}/{len(targets)}] {cl}: {t}',flush=True)
    print('Finished. Results:',dest)
    print('available_candidate is not proof of correct content. Review redirects and soft errors.')
if __name__=='__main__': main()
