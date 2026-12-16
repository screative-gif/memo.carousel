import argparse, hashlib, json, os, re, time
from pathlib import Path
from urllib.parse import urlencode,urlsplit
from urllib.request import Request,urlopen
from urllib.error import HTTPError

def api(route,**params):
    base='https://graph.facebook.com/'+os.environ['IG_VERSION']+'/'
    body=urlencode(params).encode() if params else None
    req=Request(base+route,body,{'Authorization':'Bearer '+os.environ['IG_TOKEN']})
    try:
        with urlopen(req,timeout=60) as response:
            return json.load(response)
    except HTTPError as e:
        try:
            error=json.loads(e.read(65536))['error']
            details=' '.join(f'{k}={error[k]}' for k in ('code','error_subcode')
                             if type(error.get(k)) is int)
        except (ValueError, KeyError, TypeError, AttributeError):
            details=''
        raise SystemExit(f'Meta HTTP {e.code} {details}'.strip()) from None

TARGET='17841445364641877'

def verify_account():
    if not os.getenv('IG_TOKEN') or not re.fullmatch(r'v[0-9]+[.]0',os.getenv('IG_VERSION','')):
        raise SystemExit('Konfigurasi IG_TOKEN dan IG_VERSION diperlukan')
    profile=api(TARGET+'?fields=id,username')
    if str(profile.get('id'))!=TARGET or profile.get('username','').lower()!='memorisdotid':
        raise SystemExit('Identitas Memoris tidak cocok. Publikasi ditahan.')
    return TARGET

def ready(key):
    for _ in range(30):
        state=api(key+'?fields=status_code')['status_code']
        if state=='FINISHED': return key
        if state!='IN_PROGRESS': raise SystemExit(state)
        time.sleep(10)
    raise SystemExit('Waktu tunggu habis')

def run(path,live):
    if 'simulasi-01' in path.resolve().parts and live: raise SystemExit('Simulasi tidak boleh tayang')
    raw=path.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    qa=path.with_name('qa.sha256')
    if not qa.exists() or qa.read_text().split()[:1]!=[digest]:
        raise SystemExit('QA belum lulus atau paket berubah')
    post=json.loads(raw)
    urls=post['images']
    caption=post['caption']
    if (post['account']!='memorisdotid' or not caption.strip() or len(caption)>2200
        or not 2<=len(urls)<=10 or len(set(urls))!=len(urls)
        or any(urlsplit(u).scheme!='https' or not urlsplit(u).hostname or urlsplit(u).hostname=='example.org' for u in urls)):
        raise SystemExit('Paket tidak valid')
    if not live: return 'Simulasi lokal lulus'
    uid=verify_account()
    receipt=Path(__file__).resolve().parent/(digest+'.receipt')
    if receipt.exists(): raise SystemExit('Periksa bukti publikasi sebelumnya')
    ids=[ready(api(uid+'/media',image_url=u,is_carousel_item='true')['id']) for u in urls]
    parent=ready(api(uid+'/media',media_type='CAROUSEL',children=','.join(ids),caption=caption)['id'])
    with receipt.open('x') as f: f.write('PENDING '+parent+'\n')
    result=api(uid+'/media_publish',creation_id=parent)['id']
    with receipt.open('a') as f: f.write('PUBLISHED '+result+'\n')
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('path',type=Path)
    parser.add_argument('--live',action='store_true')
    args=parser.parse_args()
    print(run(args.path,args.live))
