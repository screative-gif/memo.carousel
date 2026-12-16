"""Discord REST bridge. No gateway or second bot process required."""
import json, os, re, subprocess, sys
from pathlib import Path
from urllib.parse import quote
from datetime import datetime, timezone, timedelta
WIB=timezone(timedelta(hours=7))
KEYS=[str(i)+'️⃣' for i in range(1,10)]+['🔟']

def select(topics,votes):
    assert len(topics)==len(votes)==10 and len({t['title'].strip().casefold() for t in topics})==10
    assert all(0<=t['weight']<=100 for t in topics)
    return sorted(range(10),key=lambda i:(-votes[i],-topics[i]['weight'],i))[:3]

def api(route,method='GET',payload=None,files=()):
    token=os.environ['DISCORD_BOT_TOKEN']
    if not re.fullmatch(r'[\w.-]+',token): raise ValueError('Invalid bot secret')
    args=['curl','-sS','--fail','--max-time','40','-K','-','-X',method,'https://discord.com/api/v10/'+route]
    if payload is not None:
        payload['allowed_mentions']={'parse':[]}
        args+=['--form-string','payload_json='+json.dumps(payload)]
        for i,p in enumerate(files):
            if not re.fullmatch(r'[\w./-]+\.jpg',str(p)): raise ValueError('JPEG path')
            args+=['-F',f'files[{i}]=@{p};type=image/jpeg']
    data=subprocess.check_output(args,input=f'header = "Authorization: Bot {token}"\n'.encode())
    return json.loads(data) if data else None

def reactions(base,msg):
    results={}
    for react in msg.get('reactions',[]):
        e=react['emoji']
        key=e['name']+(':'+e['id'] if e.get('id') else '')
        users=set()
        after='0'
        while True:
            rows=api(base+'/'+msg['id']+'/reactions/'+quote(key,safe='')+'?limit=100&after='+after)
            users.update(u['id'] for u in rows if not u.get('bot'))
            if len(rows)<100: break
            after=rows[-1]['id']
        results[key]=len(users)
    return results

def main(cmd,folder):
    d=Path(folder)
    guild,channel='930730138310692875','1572869528201859143'
    assert guild.isdigit() and channel.isdigit()
    root='channels/'+channel
    me=api('users/@me')
    assert me['bot'] and api(root)['guild_id']==guild
    base=root+'/messages'
    if cmd=='check':
        api(base+'?limit=1')
        return me['username']
    def send(tag,body,files=()):
        assert 0<len(body)<=2000 and len(files)<=10
        receipt=d/(tag+'.id')
        with receipt.open('x') as f:f.write('PENDING')
        msg=api(base,'POST',{'content':body},files)
        receipt.write_text(msg['id'])
        return msg['id']
    def read(tag):
        mid=(d/(tag+'.id')).read_text()
        assert mid.isdigit()
        m=api(base+'/'+mid)
        assert m['author']['id']==me['id']
        return m
    if cmd in ('ballot','rank'):
        topics=json.loads((d/'topics.json').read_text())
        select(topics,[0]*10)
        body='Pilih topik lewat reaction sampai 11.00 WIB.\n'+'\n'.join(f"{k} {t['title']} ({t['weight']}/100)" for k,t in zip(KEYS,topics))
        if d.name=='simulasi-01':
            body='🧪 SIMULASI MEMORIS · Tidak akan tayang di Instagram.\nPilih topik favorit lewat reaction. Voting ditutup saat rekap manual. Angka dalam kurung = skor editorial.\n'+body.split('\n',1)[1]
        if cmd=='ballot':
            mid=send(cmd,body)
            for k in KEYS:api(base+'/'+mid+'/reactions/'+quote(k) + '/@me','PUT')
            return mid
        m=read('ballot')
        assert m['content']==body and all(k in [r['emoji']['name'] for r in m.get('reactions',[]) if r['me']] for k in KEYS)
        counts=reactions(base,m)
        votes=[counts[k] for k in KEYS]
        result={'votes':votes,'days':dict(zip(['MO','WE','FR'],[topics[i] for i in select(topics,votes)]))}
        with (d/'rank.json').open('x') as f:json.dump(result,f)
        return result
    if cmd in ('review','final'):
        link=(d/'canva.txt').read_text().strip()
        assert re.fullmatch(r'https://(?:www\.)?canva\.com/(?:design/\S+|d/[A-Za-z0-9_-]+)',link)
        files=sorted(d.glob('[0-9][0-9].jpg'))
        assert 2<=len(files)<=10
        title='Review sampai 14.00 WIB. ✅ setuju · ✏️ revisi + reply detail · 🛑 tahan' if cmd=='review' else 'Versi final'
        if 'simulasi-01' in d.parts:
            title='🧪 SIMULASI MEMORIS · Tanpa publikasi Instagram · '+title.replace(' sampai 14.00 WIB','')
        return send(cmd,title+'\n'+link+'\n\n'+(d/'caption.txt').read_text(),files)
    if cmd=='feedback':
        m=read('review')
        counts=reactions(base,m)
        before=None
        replies=[]
        while True:
            rows=api(base+'?limit=100'+('&before='+before if before else ''))
            for r in rows:
                if not r['author'].get('bot') and (r.get('message_reference') or {}).get('message_id')==m['id']:
                    if not r.get('content'):raise ValueError('Reply unreadable or attachment only. Hold.')
                    replies.append([r['timestamp'],r['content']])
            if len(rows)<100 or int(rows[-1]['id'])<=int(m['id']):break
            before=rows[-1]['id']
        return {'replies':replies,'reactions':counts}
    if cmd=='clarify':return send(cmd,'Boleh reply ke pesan review dengan nomor slide dan detail revisinya? Posting ditahan dulu sampai jelas.')
    if cmd=='report':
        from publish import api as ig
        mid=(d/'media.id').read_text().strip()
        assert mid.isdigit()
        post=ig(mid+'?fields=username,permalink')
        assert post['username'].lower()=='memorisdotid'
        return send(cmd,'Sudah tayang di @memorisdotid 🎉 '+post['permalink'])
    raise ValueError(cmd)
if __name__=='__main__':print(json.dumps(main(*sys.argv[1:]),ensure_ascii=False))
