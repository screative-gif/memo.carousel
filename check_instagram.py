"""Read-only Facebook Graph checks for the Memoris Instagram account."""
from publish import api, verify_account

def check():
    print('GET graph.facebook.com • identitas akun')
    uid = verify_account()
    print('Akun terverifikasi @memorisdotid', uid)
    print('GET graph.facebook.com • kuota publikasi')
    rows = api(uid + '/content_publishing_limit?fields=quota_usage,config').get('data')
    if not rows or 'quota_usage' not in rows[0]:
        raise SystemExit('Kuota belum terverifikasi')
    print('Pemakaian kuota', rows[0]['quota_usage'])
    print('Batas', rows[0].get('config', {}).get('quota_total', 'tidak dilaporkan'))

if __name__ == '__main__':
    check()
