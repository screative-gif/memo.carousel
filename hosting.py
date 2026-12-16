"""Signed Cloudinary uploads. Only use upload_slide on approved JPEG files."""
import hashlib
import os
import re
import secrets
import sys
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from PIL import Image

def client():
    import cloudinary
    import cloudinary.uploader
    cfg = {}
    for field in ('cloud_name', 'api_key', 'api_secret'):
        key = 'CLOUDINARY_' + field.upper()
        if not os.getenv(key):
            raise SystemExit('Belum tersedia ' + key)
        cfg[field] = os.environ[key]
    if not re.fullmatch('[a-zA-Z0-9_-]+', cfg['cloud_name']):
        raise SystemExit('Cloud name tidak valid')
    cloudinary.config(**cfg, secure=True, signature_algorithm='sha256')
    return cloudinary.uploader

def upload_slide(path):
    raw = Path(path).read_bytes()
    with Image.open(BytesIO(raw)) as im:
        if im.format != 'JPEG' or im.size != (1080,1350):
            raise ValueError('JPEG 1080x1350 diperlukan')
        im.load()
    key = 'memoris/final/' + hashlib.sha256(raw).hexdigest()
    return verified(client(), raw, key)

def jpeg_identity(data):
    with Image.open(BytesIO(data)) as im:
        if im.format != 'JPEG' or im.size != (1080, 1350) or im.mode != 'RGB':
            raise ValueError('Perlu JPEG RGB 1080x1350')
        im.load()
        return (im.getexif().get(274, 1), im.info.get('icc_profile'), im.tobytes())

def verified(api, raw, key):
    original = jpeg_identity(raw)
    result = api.upload(raw, public_id=key, overwrite=False, resource_type='image')
    url = result['secure_url']
    if result['public_id'] != key or not url.startswith('https://res.cloudinary.com/'):
        raise ValueError('URL atau ID salah')
    with urlopen(url, timeout=30) as response:
        limit = 8 * 1024 * 1024
        delivered = response.read(limit + 1)
    if len(delivered) > limit or not delivered.endswith(b'\xff\xd9'):
        raise ValueError('JPEG terlalu besar atau tidak lengkap')
    if delivered != raw:
        if result.get('etag') != hashlib.md5(raw, usedforsecurity=False).hexdigest():
            raise ValueError('Checksum upload tidak cocok')
        if jpeg_identity(delivered) != original:
            raise ValueError('Piksel, orientasi atau profil warna berubah')
        print('Byte berbeda. Checksum upload cocok dan tampilan JPEG identik.')
    return url

def probe():
    api = client()
    key = 'memoris/probe/' + secrets.token_hex(16)
    buf = BytesIO()
    Image.new('RGB',(1080,1350),'#AA42F9').save(buf,'JPEG')
    try:
        verified(api,buf.getvalue(),key)
    finally:
        if api.destroy(key,invalidate=True)['result'] not in ('ok','not found'):
            raise RuntimeError('Cleanup')
    print('Upload, verifikasi HTTPS dan penghapusan berhasil')

if __name__ == '__main__':
    marker = Path('runs/.probe')
    if sys.argv[1:] == ['start']:
        marker.parent.mkdir(exist_ok=True)
        if not marker.exists():
            marker.write_text(secrets.token_hex(16))
        print('Penanda sesi',marker.read_text())
        try:
            probe()
        except Exception as exc:
            raise SystemExit('Cek Cloudinary dan folder memoris/probe. ' + type(exc).__name__) from None
    elif len(sys.argv)==3 and sys.argv[1]=='verify':
        if not marker.exists() or marker.read_text()!=sys.argv[2]:
            raise SystemExit('Penanda sesi tidak ditemukan atau berbeda')
        print('Penanda sesi cocok')
    else:
        raise SystemExit('python3 hosting.py start | verify PENANDA')
