#!/usr/bin/env python3
"""猫卡牌组商店 · 生成牌组包与 catalog.json

用法：python3 tools/build_catalog.py [--check | --catalog-only | --only id1,id2]

--only 只重打指定牌组的包；其余牌组沿用现有包与哈希，用于局部更新，
避免仓库级声明文件变动时连带重打无关牌组。
"""
import base64
import io
import hashlib
import json
import os
import sys
import zipfile
import argparse
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECKS = os.path.join(BASE, 'decks')
PACKS = os.path.join(BASE, 'packs')
CATALOG = os.path.join(BASE, 'catalog.json')
MIME = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp'}
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)


def read_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def find_face(faces_dir, rel):
    name = os.path.basename(rel)
    path = os.path.join(faces_dir, name)
    if not os.path.isfile(path):
        raise SystemExit('缺少源图：%s（来自 %s）' % (path, rel))
    return path


def build_pack(deck, meta, faces_dir, out_path):
    images = {}
    entries = {}
    index = {}

    def put(src_path, holder, key, images_map):
        src_path = os.path.abspath(src_path)
        if src_path not in index:
            ext = os.path.splitext(src_path)[1].lower()
            if ext not in MIME:
                raise SystemExit('不支持的图片格式：%s' % src_path)
            rel = 'images/%d%s' % (len(index), ext)
            index[src_path] = rel
            images_map[rel] = MIME[ext]
            entries[rel] = src_path
        holder[key] = index[src_path]

    manifest = {
        'app': 'moka', 'kind': 'moka-deck-v1', 'ver': 2,
        'exportedAt': meta.get('updatedAt') or '2026-12-16T00:00:00.000Z',
        'images': images,
        'deck': {
            'name': deck.get('name', ''),
            'backImagePath': None,
            'backTemplate': None,
            'backColor': (deck.get('back') or {}).get('color') or '#8a7a3a',
            'useRev': bool(deck.get('useRev')),
            'hiRes': bool(deck.get('hiRes')),
            'backEdge': deck.get('backEdge') is not False,
            'faceEdge': deck.get('faceEdge') is not False,
            'cards': [],
        },
    }
    # 立体材质及随牌背取色结果随包下发；未配置的牌组沿用旧格式。
    if deck.get('paper'):
        manifest['deck']['paper'] = deck['paper']
    # 牌组说明随包下发（结构同内置牌组的 manual），装好后牌库里的「说明」直接读它。
    if deck.get('manual'):
        manifest['deck']['manual'] = deck['manual']
    for ext in ('.jpg', '.jpeg', '.png', '.webp'):
        bp = os.path.join(faces_dir, '_back' + ext)
        if os.path.isfile(bp):
            put(bp, manifest['deck'], 'backImagePath', images)
            break
    else:
        raise SystemExit('%s 缺少 faces/_back.jpg（或 png/webp）' % deck.get('key'))
    style = deck.get('cardStyle') or {}
    for c in deck.get('cards') or []:
        card = json.loads(json.dumps(c))
        # deck.cardStyle 是整副默认样式；单卡没写的字段在这里补上，免得上架后回落成应用默认样式。
        for k, v in style.items():
            if card.get(k) is None:
                card[k] = v
        img, img_hi = card.get('image'), card.get('imageHi')
        card.pop('image', None)
        card.pop('imageHi', None)
        card.pop('imagePath', None)
        card.pop('imageHiPath', None)
        if img:
            put(find_face(faces_dir, img), card, 'imagePath', images)
        if img_hi:
            put(find_face(faces_dir, img_hi), card, 'imageHiPath', images)
        manifest['deck']['cards'].append(card)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tmp = out_path + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        zi = zipfile.ZipInfo('manifest.json', FIXED_ZIP_TIME)
        zi.compress_type = zipfile.ZIP_DEFLATED
        zi.external_attr = 0o644 << 16
        z.writestr(zi, json.dumps(manifest, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))
        for rel in sorted(entries):
            zi = zipfile.ZipInfo(rel, FIXED_ZIP_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            with open(entries[rel], 'rb') as f:
                z.writestr(zi, f.read())
        # 把本牌组的权利声明与仓库总声明一起放进下载包，离线保存后声明不丢。
        for ref, label in ((os.path.join(BASE, 'NOTICE'), 'NOTICE'),
                           (os.path.join(os.path.dirname(faces_dir), 'RIGHTS.md'), 'RIGHTS.md')):
            if os.path.isfile(ref):
                zi = zipfile.ZipInfo(label, FIXED_ZIP_TIME)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o644 << 16
                with open(ref, 'rb') as f:
                    z.writestr(zi, f.read())
    os.replace(tmp, out_path)
    return len(manifest['deck']['cards'])


def thumbnail(path):
    # 一次请求即可离线显示整份目录。原封面路径留给旧版客户端与仓库首页。
    from PIL import Image
    with Image.open(path) as im:
        im.thumbnail((144, 216), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.convert('RGB').save(buf, 'WEBP', quality=82, method=6)
    return base64.b64encode(buf.getvalue()).decode('ascii')


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--catalog-only', action='store_true', help='只更新清单和缩略图，不改 ZIP')
    mode.add_argument('--check', action='store_true', help='只校验清单与现有包是否一致')
    mode.add_argument('--only', metavar='id1,id2', help='只重打这些牌组的包，其余沿用现有包')
    args = parser.parse_args()
    check = args.check
    only = set(filter(None, (args.only or '').split(',')))
    if only:
        known = set()
        for name in os.listdir(DECKS):
            mp = os.path.join(DECKS, name, 'meta.json')
            if os.path.isfile(mp):
                known.add(read_json(mp).get('id'))
        missing = sorted(only - known)
        if missing:
            parser.error('--only 里有不存在的牌组：%s' % ', '.join(missing))
    seen_only = set()
    decks_out = []
    date_candidates = []
    for name in sorted(os.listdir(DECKS)):
        dd = os.path.join(DECKS, name)
        dp = os.path.join(dd, 'deck.json')
        mp = os.path.join(dd, 'meta.json')
        if not os.path.isfile(dp):
            continue
        if not os.path.isfile(mp):
            raise SystemExit('缺少 %s' % mp)
        deck = read_json(dp)
        meta = read_json(mp)
        if meta.get('id') != deck.get('key'):
            raise SystemExit('%s: meta.id 与 deck.key 不一致' % name)
        version = str(meta.get('version') or '1.0.0')
        order = meta.get('order')
        if order is None:
            order = 999999
        else:
            try:
                order = int(order)
            except (TypeError, ValueError):
                raise SystemExit('%s: meta.order 必须是整数' % name)
        out_path = os.path.join(PACKS, meta['id'], version + '.zip')
        updated_at = meta.get('updatedAt')
        if updated_at and re.match(r'^\d{4}-\d{2}-\d{2}', str(updated_at)):
            date_candidates.append(str(updated_at)[:10])
        before = sha256(out_path) if os.path.isfile(out_path) else None
        if check or args.catalog_only:
            if not os.path.isfile(out_path):
                raise SystemExit('缺少包：%s（先不带 --check 运行）' % out_path)
            card_count = len(deck.get('cards') or [])
        elif only and meta['id'] not in only:
            if not os.path.isfile(out_path):
                raise SystemExit('缺少包：%s（--only 时其余牌组必须已有包；先完整构建一次）' % out_path)
            card_count = len(deck.get('cards') or [])
        else:
            card_count = build_pack(deck, meta, os.path.join(dd, 'faces'), out_path)
            if only:
                seen_only.add(meta['id'])
        item = {
            'id': meta['id'],
            'name': deck.get('name', ''),
            'version': version,
            'author': meta.get('author') or '猫卡',
            'summary': meta.get('summary') or '',
            'tags': meta.get('tags') or [],
            'order': order,
            'cardCount': card_count,
            'size': os.path.getsize(out_path),
            'sha256': sha256(out_path),
            'cover': meta.get('cover') or '',
            'pack': 'packs/%s/%s.zip' % (meta['id'], version),
            'minAppVersion': meta.get('minAppVersion') or '3.0.5',
            'license': meta.get('license') or '',
            'attribution': meta.get('attribution') or '',
        }
        if meta.get('cover') and not os.path.isfile(os.path.join(BASE, item['cover'])):
            raise SystemExit('缺少封面：%s' % item['cover'])
        if item['cover']:
            item['thumbWebp'] = thumbnail(os.path.join(BASE, item['cover']))
        decks_out.append(item)
        if not check and before != item['sha256']:
            print('  包已更新：%s %s -> %s' % (item['pack'], (before or '新')[:10], item['sha256'][:10]))
    if only and not check:
        missing = sorted(only - seen_only)
        if missing:
            raise SystemExit('--only 里有不存在的牌组：%s' % ', '.join(missing))
    if date_candidates:
        catalog_date = max(date_candidates)
    else:
        catalog_date = ''
        if os.path.isfile(CATALOG):
            try:
                catalog_date = str(read_json(CATALOG).get('updatedAt') or '')[:10]
            except Exception:
                catalog_date = ''
        if not catalog_date:
            import datetime
            catalog_date = datetime.date.today().isoformat()
    catalog = {
        'format': 1,
        'updatedAt': catalog_date,
        'store': '猫卡牌组商店',
        # ★ 2026-12-16：按 meta.order 显式排序，不再按中文名（「三星/五星/全部/四星」会被排乱）。
        'decks': sorted(decks_out, key=lambda x: (x.get('order', 999999), x['id'])),
    }
    text = json.dumps(catalog, ensure_ascii=False, indent=2) + '\n'
    if len(text.encode('utf-8')) > 512 * 1024:
        raise SystemExit('清单超过客户端 512 KiB 上限，请减小缩略图后再发布')
    if check:
        if not os.path.isfile(CATALOG) or open(CATALOG, encoding='utf-8').read() != text:
            raise SystemExit('catalog.json 与源数据不一致（重新运行脚本）')
        print('✓ 校验通过：%d 副牌组，包与清单一致' % len(decks_out))
    else:
        with open(CATALOG, 'w', encoding='utf-8') as f:
            f.write(text)
        print('✓ 已生成 catalog.json，共 %d 副牌组' % len(decks_out))
        for d in decks_out:
            print('  %s %s · %d 张 · %.1f KB' % (d['id'], d['version'], d['cardCount'], d['size'] / 1024.0))


if __name__ == '__main__':
    main()
