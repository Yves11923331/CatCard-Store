#!/usr/bin/env python3
"""猫卡光锥原图分片；Python 3.9+，依赖 Pillow，整个过程不联网。

在商店根目录执行：
  python3 tools/build_originals.py --source /tmp/lightcone-src --index source-index.json
  python3 tools/build_originals.py --check
  python3 tools/build_originals.py --check --index source-index.json

--index 为 Mar-7th/StarRailRes 的 image/light_cone_portrait 目录的 GitHub
Contents API 列表（固定 ref 03907e798b46f9eb109a1f882055cdf49ce3d374）。
只以星级牌组中出现的编号选图，排除上游测试文件。不转码、不去边。
--check 不需要源目录，逐片复算索引；附带 --index 时还核对上游 Git SHA。
普通 catalog、旧 ZIP 和源图只读。v1 是不可变快照：已有文件须完全一致，
否则停止；更新内容应另开版本目录。索引最后发布，parts 下标从 0 开始。
"""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'originals' / 'v1'
LIMIT = 16 * 1024 * 1024
STARS = ('3', '4', '5')
ALL = 'lightcone'
BASE_VERSION = '1.2.0'  # v1 索引绑定首次发布时的四个 ZIP。
DOCS = ('NOTICE', 'RIGHTS.md', 'AGPL-3.0.txt', 'ORIGINALS.md')


def require(ok, message):
    if not ok:
        raise SystemExit('错误：' + str(message))


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def preview_hash(webp):
    # io.hydrateZip 的 dataURL 全为 ASCII；data.js imgHash 的移位加法等于乘 FNV 素数。
    url = b'data:image/webp;base64,' + base64.b64encode(webp)
    h = 0x811c9dc5
    for byte in url[::7]:
        h = ((h ^ byte) * 0x01000193) & 0xffffffff
    return f'{len(url)}:{h:x}'


def base_decks():
    catalog = load(ROOT / 'catalog.json')['decks']
    decks, ids, hashes, by_preview = {}, {}, {}, {}
    for suffix in ('', *STARS):
        key = ALL + suffix
        matches = [e for e in catalog if e['id'] == key]
        require(len(matches) == 1, key + ' 清单重复或缺失')
        entry = matches[0]
        path = ROOT / entry['pack']
        source = ROOT / 'decks' / key
        deck = load(source / 'deck.json')
        require(deck['key'] == key and path == ROOT / 'packs' / key / (entry['version'] + '.zip'), key)
        require(path.stat().st_size == entry['size'] and digest(path.read_bytes()) == entry['sha256'], path)
        frozen = ROOT / 'packs' / key / (BASE_VERSION + '.zip')
        decks[key] = {'sha256': digest(frozen.read_bytes()), 'parts': []}
        order = ids[key] = []
        with zipfile.ZipFile(path) as z, zipfile.ZipFile(frozen) as original:
            m = json.loads(z.read('manifest.json'))
            baseline = json.loads(original.read('manifest.json'))['deck']['cards']
            require((m['app'], m['kind'], m['ver']) == ('moka', 'moka-deck-v1', 2), key + ' 格式')
            packed = m['deck']['cards']
            require(len(baseline) == len(packed) == len(deck['cards']) == entry['cardCount'] > 0, key + ' 张数')
            for n, (src, card) in enumerate(zip(deck['cards'], packed)):
                match = re.fullmatch(r'assets/deckimg/' + key + r'/([0-9]+)\.webp', src['image'])
                require(match and not src.get('imageHi'), f'{key} #{n} 图片引用')
                cid = match[1]
                ref = card['imagePath']
                require(re.fullmatch(r'images/[0-9]+\.webp', ref) and m['images'][ref] == 'image/webp', ref)
                fields = ('name', 'keyword', 'meaning')
                require(all(src[k] == card[k] for k in fields), f'{key} #{n} 卡序或文本不符')
                webp = z.read(ref)
                require(webp == original.read(baseline[n]['imagePath']), f'{key} {cid} 牌面与原图 v1 基线不符')
                require(webp == (source / 'faces' / (cid + '.webp')).read_bytes(), f'{key} {cid} 牌面不符')
                require(webp[:4] == b'RIFF' and webp[8:12] == b'WEBP', f'{key} {cid} 并非 WebP')
                # 合集先算一次；分组须逐字节对应（SHA-256），才能共用同一个 preview。
                if not suffix:
                    ph = preview_hash(webp)
                    require(ph not in by_preview, f'预览指纹冲突 {cid} / {by_preview.get(ph)}')
                    by_preview[ph] = cid
                    hashes[cid] = (digest(webp), ph)
                else:
                    require(cid in hashes and hashes[cid][0] == digest(webp), f'{key} {cid} 与合集图不一致，不能共享')
                order.append(cid)
        require(order == sorted(set(order), key=int), key + ' 编号重复或排序不正确')
    union = [cid for star in STARS for cid in ids[ALL + star]]
    require(sorted(union, key=int) == ids[ALL], '三个星级不构成合集的无重复划分')
    return decks, ids, hashes


def documents(star):
    # 根 NOTICE 和牌组声明会随新版本变化。已发布的 v1 文档取自该星级首片，
    # 再对所有分片逐字节复核，连同首片的 SHA-256 一起对照已发布的索引。
    first = OUT / f'{star}-01.zip'
    if first.is_file():
        require(first.stat().st_size <= LIMIT, first)
        with zipfile.ZipFile(first) as z:
            for name in DOCS:
                info = z.getinfo(name)
                require(info.compress_type == zipfile.ZIP_STORED and info.file_size <= LIMIT, name)
            return [(name, z.read(name)) for name in DOCS]
    folder = ROOT / 'decks' / (ALL + star)
    return [(name, ((folder if name == 'RIGHTS.md' else ROOT) / name).read_bytes()) for name in DOCS]


def validate_png(name, raw, upstream):
    if upstream is not None:
        git_hash = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
        require(upstream.get(name) == git_hash, name + ' 上游 Git SHA 不符或缺失')
    with Image.open(io.BytesIO(raw)) as im:
        require(im.format == 'PNG', name + ' 不是 PNG')
        im.verify()
    with Image.open(io.BytesIO(raw)) as im:
        im.load()


def publish(path, data, check):
    if path.exists() or check:
        require(path.is_file() and path.read_bytes() == data, f'{path} 不存在或内容不一致，拒绝覆盖')
    else:
        with path.open('xb') as f:
            f.write(data)


def zip_size(name, raw):
    # 无压缩、无扩展字段、无 data descriptor；本地头 30 + 中央目录头 46。
    return 76 + 2 * len(name.encode('ascii')) + len(raw)


def build_zip(entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', allowZip64=False) as z:
        for name, raw in entries:
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o644 << 16
            z.writestr(info, raw, compress_type=zipfile.ZIP_STORED)
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--index', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if not args.check and not (args.source and args.index):
        parser.error('构建需要 --source 和 --index')
    upstream = None
    if args.index:
        files = load(args.index)
        require(isinstance(files, list), '--index 不是 GitHub Contents 列表')
        upstream = {f['name']: f['sha'] for f in files}
        require(len(upstream) == len(files), '上游索引重名')
    decks, ids, hashes = base_decks()
    parts = []
    existing = {}
    if args.check:
        # 只从本地固定目录读取，不信任索引中的外部路径或下标。
        for path in sorted(OUT.glob('*.zip')):
            require(re.fullmatch(r'[345]-[0-9]{2,}\.zip', path.name) and path.stat().st_size <= LIMIT, path)
            with zipfile.ZipFile(path) as z:
                for info in z.infolist():
                    name = info.filename
                    require(info.compress_type == zipfile.ZIP_STORED and info.file_size <= LIMIT, name)
                    if name not in DOCS:
                        require(re.fullmatch(r'[0-9]+\.png', name) and name not in existing, '非法或重复文件 ' + name)
                        existing[name] = path
    else:
        OUT.mkdir(parents=True, exist_ok=True)
    for star in STARS:
        key = ALL + star
        docs = documents(star)
        overhead = 22 + sum(zip_size(*item) for item in docs)
        images = []
        size = overhead

        def flush():
            path = OUT / f"{star}-{len(decks[key]['parts']) + 1:02d}.zip"
            raw = build_zip(images + docs)
            require(len(raw) == size <= LIMIT, f'{path} 分片大小异常')
            publish(path, raw, args.check)
            for k in (ALL, key):
                decks[k]['parts'].append(len(parts))
            parts.append({'path': path.relative_to(ROOT).as_posix(), 'size': size, 'sha256': digest(raw),
                          'images': [{'id': name[:-4], 'preview': hashes[name[:-4]][1], 'sha256': digest(data)}
                                     for name, data in images]})
            images.clear()

        for cid in ids[key]:
            name = cid + '.png'
            if args.check:
                require(name in existing, '缺原图 ' + name)
                with zipfile.ZipFile(existing.pop(name)) as z:
                    data = z.read(name)
                if args.source:
                    require((args.source / name).read_bytes() == data, name + ' 与源图不一致')
            else:
                data = (args.source / name).read_bytes()
            validate_png(name, data, upstream)
            cost = zip_size(name, data)
            require(overhead + cost <= LIMIT, name + ' 单图超过分片上限')
            if size + cost > LIMIT:
                flush()
                size = overhead
            images.append((name, data))
            size += cost
        if images:
            flush()
    require(not existing, '分片中有多余 PNG')
    require(set(OUT.glob('*.zip')) == {ROOT / p['path'] for p in parts}, '存在额外分片')
    payload = {'format': 1, 'decks': decks, 'parts': parts}
    publish(OUT / 'index.json', (json.dumps(payload, indent=2, ensure_ascii=False) + '\n').encode(), args.check)
    print('校验通过' if args.check else '已生成', len(hashes), '张原图，共', len(parts), '片，最大', max(p['size'] for p in parts), '字节')


if __name__ == '__main__':
    main()
