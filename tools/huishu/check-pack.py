"""Check what is actually delivered to CatCard, including alignment in the encoded WebPs."""
import base64
import hashlib
from io import BytesIO
import json
import zipfile

from PIL import Image
from build import BASE, DECK, generate, words


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def verify_image(data, fmt, size):
    im = Image.open(BytesIO(data))
    assert im.size == size and im.format == fmt and not getattr(im, 'is_animated', False)
    im.load()
    return im.convert('RGB')


def port(im, right, green):
    # Sample inside the coloured stroke. The green line has a cream centre stripe.
    x = 989 if right else 90
    ink = (18, 100, 98) if green else (194, 62, 40)
    def colour(x, y):
        return max(abs(a-b) for a,b in zip(im.getpixel((x,y)),ink)) < 40
    positions = (1204,1364) if green else (256,416)
    hits = [colour(x,y+9) and colour(x,y-9) for y in positions]
    assert sum(hits) == 1
    i = hits.index(True)
    # A point near the outer corner of the half-circle lies outside the half-diamond.
    assert colour(1079-36 if right else 36, positions[i]+37) == (i==0)
    return '言事'[i]


def check():
    generate(check=True)
    meta = read(DECK/'meta.json')
    deck = read(DECK/'deck.json')
    catalog = read(BASE/'catalog.json')
    [item] = [d for d in catalog['decks'] if d['id'] == 'huishu']
    assert item['cardCount']==len(deck['cards'])==48
    assert item['version']==meta['version'] and item['name']==deck['name']=='洄书'
    verify_image((BASE/item['cover']).read_bytes(), 'JPEG', (480,720))
    verify_image(base64.b64decode(item['thumbWebp'], validate=True), 'WEBP', (144,216))
    path = BASE/item['pack']
    assert path.stat().st_size == item['size'] <= 40*1024*1024
    assert hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256']
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        assert z.read('NOTICE') == (BASE/'NOTICE').read_bytes()
        assert z.read('RIGHTS.md') == (DECK/'RIGHTS.md').read_bytes()
        m = json.loads(z.read('manifest.json'))
        assert (m['app'],m['kind'],m['ver']) == ('moka','moka-deck-v1',2)
        d = m['deck']
        assert len(d['cards'])==48 and d['name']=='洄书'
        assert all(d[k] is False for k in ('useRev','backEdge','faceEdge'))
        files = [d['backImagePath']] + [c['imagePath'] for c in d['cards']]
        assert len(set(files))==49 and m['images']==dict.fromkeys(files,'image/webp')
        assert sorted(z.namelist())==sorted(files+['manifest.json','NOTICE','RIGHTS.md'])
        hashes = set()
        for i, (file, w) in enumerate(zip(files,[None]+words())):
            data = z.read(file)
            hashes.add(hashlib.sha256(data).digest())
            name = (w['id'] if w else '_back')+'.webp'
            assert data == (DECK/'faces'/name).read_bytes(), name
            im = verify_image(data, 'WEBP', (1080,1620))
            if not i:
                continue
            code = ''.join(port(im,r,g) for r in (False,True) for g in (False,True))
            assert code == w['code'], (name,code,w['code'])
            src = deck['cards'][i-1].copy()
            assert src.pop('image') == 'assets/deckimg/huishu/'+name
            assert dict(src,imagePath=file) == d['cards'][i-1]
            assert not src['nameOn'] and not src['kwOn']
            assert (src['name'],src['keyword'],src['faceText'])==(w['name'],w['core'],w['verse'])
            assert all(w[key] in src['meaning'] for key in ('kernel','senses','other','echo','test','ask'))
        assert len(hashes)==49
    print('✓ 48 张、1 张牌背、192 个图版接口、牌文、封面及随包声明通过。')
    print(path.name,item['size'],item['sha256'])


if __name__ == '__main__':
    check()
