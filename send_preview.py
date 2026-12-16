"""Send the approved Discord test only, never Instagram."""
import os, json
from pathlib import Path
from discord_flow import api, main
os.chdir(Path(__file__).resolve().parent)
d=Path('doorway-v8')
base='channels/1572869528201859143/messages'
title='[Tes internal] Doorway Effect v8'
files=[d/f'{i:02}.jpg' for i in range(1,8)]
caption=(d/'caption.txt').read_text().strip()
body=title+'\n\n'+caption
def verify(msg):
    if msg['content']!=body or [x['filename'] for x in msg['attachments']]!=[p.name for p in files]:
        raise SystemExit('Periksa pesan secara manual. Jangan ulangi.')
    print('https://discord.com/channels/930730138310692875/1572869528201859143/'+msg['id'])
def run():
    if not os.getenv('DISCORD_BOT_TOKEN'):
        raise SystemExit('DISCORD_BOT_TOKEN belum tersedia di sesi ini. Tidak ada pesan terkirim.')
    main('check',d)
    receipt=d/'preview.id'
    if receipt.exists():
        mid=receipt.read_text().strip()
        if not mid.isdigit():raise SystemExit('Status belum pasti. Cek Discord dulu.')
        return verify(api(base+'/'+mid))
    uid=api('users/@me')['id']
    for m in api(base+'?limit=100'):
        if m['author']['id']==uid and m['content'].startswith(title):
            return verify(m)
    if not all(p.is_file() for p in files) or caption!=json.loads((d/'post.json').read_text())['caption']:
        raise SystemExit('Cek paket.')
    with receipt.open('x') as f:f.write('PENDING')
    result=api(base,'POST',{'content':body,'nonce':'memoris-doorway-v8','enforce_nonce':True},files)
    receipt.write_text(result['id'])
    verify(api(base+'/'+result['id']))
if __name__=='__main__':run()
