#!/usr/bin/env python3
"""参数化牌组工作流。

用法：
  python3 tools/deck_workflow.py ziwei28
  python3 tools/deck_workflow.py ziwei28 --preset tools/deck_workflows/ziwei28.json
  python3 tools/deck_workflow.py ziwei28 --no-build
  python3 tools/deck_workflow.py ziwei28 --dry-run

预设 JSON（默认 tools/deck_workflows/<id>.json）：
{
  "version": "1.1.0",                    # 可选，写入 meta.json
  "deck": {"name": "新牌组名"},           # 可选，改牌组顶层字段（不含 key/cards/cardStyle）
  "keywords": {"紫微": ["帝座", "统筹", "孤高"], ...},
  "keywordCount": 2,                     # 可选，每张卡取前 N 个关键词
  "keywordSeparator": " · ",
  "cardStyle": {"kwFs": 84, "kwWrap2": false},
  "syncCards": true                      # 可选，把整副 cardStyle 同步到每张卡
}

说明：
- keywords 是完整关键词源；不提供时从当前 keyword 拆开。保留完整源，
  以后改 keywordCount 就能在 1/2/3 个关键词之间来回调整。
- cardStyle 只覆盖给出的字段；STYLE_KEYS 同步写进 deck.cardStyle 和每张卡，
  kwWrap2 等卡级字段只写每张卡。syncCards=true 时再把 deck.cardStyle 全量
  复制到每张卡，保证商店包导入后样式不丢。
- 默认只重打这一副牌组并校验；改动提交前请自行确认预设里的 version。
"""
import argparse
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLE_KEYS = {
    'nameVy', 'nameH', 'nameFs', 'nameBg', 'nameBgA', 'nameFont', 'nameBgStyle',
    'kwVy', 'kwH', 'kwFs', 'kwBg', 'kwBgA', 'kwFont', 'kwBgStyle',
    'autoFit', 'nameWeight', 'kwWeight', 'nameOn', 'kwOn',
    'faceBg', 'faceTex', 'faceTexA', 'nameColor', 'kwColor',
    'imgScale', 'imgX', 'imgY', 'imgFilter',
}
CARD_KEYS = {'kwWrap2'}


def load_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save_json(path, obj):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')


def split_keywords(text, sep):
    return [x.strip() for x in str(text or '').split(sep) if x.strip()]


def fail(msg):
    raise SystemExit('deck_workflow: ' + msg)


def main():
    ap = argparse.ArgumentParser(description='参数化调整一副猫卡牌组并重打包')
    ap.add_argument('deck', help='牌组 id，例如 ziwei28')
    ap.add_argument('--preset', help='预设 JSON 路径；默认 tools/deck_workflows/<id>.json')
    ap.add_argument('--no-build', action='store_true', help='只写源数据，不重打包')
    ap.add_argument('--dry-run', action='store_true', help='只预览，不写文件')
    args = ap.parse_args()

    deck_dir = os.path.join(BASE, 'decks', args.deck)
    deck_path = os.path.join(deck_dir, 'deck.json')
    meta_path = os.path.join(deck_dir, 'meta.json')
    preset_path = args.preset or os.path.join(BASE, 'tools', 'deck_workflows', args.deck + '.json')
    if not os.path.isfile(deck_path) or not os.path.isfile(meta_path):
        fail('找不到牌组：' + args.deck)
    if not os.path.isfile(preset_path):
        fail('找不到预设：' + preset_path)

    deck = load_json(deck_path)
    meta = load_json(meta_path)
    preset = load_json(preset_path)
    deck_over = preset.get('deck') or {}
    if not isinstance(deck_over, dict):
        fail('deck 必须是对象')
    for key, value in deck_over.items():
        if key in ('key', 'cards', 'cardStyle'):
            fail('deck 不允许覆盖：' + key)
        deck[key] = value
    cards = deck.get('cards') or []
    names = {c.get('name') for c in cards}
    keyword_map = preset.get('keywords') or {}
    if not isinstance(keyword_map, dict):
        fail('keywords 必须是 {卡名: [关键词, ...]}')
    unknown = sorted(set(keyword_map) - names)
    if unknown:
        fail('预设里有不存在的卡名：' + '、'.join(unknown))

    count = preset.get('keywordCount')
    if count is not None and (not isinstance(count, int) or count < 1):
        fail('keywordCount 必须是正整数')
    sep = preset.get('keywordSeparator', ' · ')
    if not isinstance(sep, str) or not sep:
        fail('keywordSeparator 不能为空')

    changed = 0
    for card in cards:
        name = card.get('name')
        src = keyword_map.get(name)
        if src is None:
            src = split_keywords(card.get('keyword', ''), sep)
        elif not isinstance(src, list):
            fail('关键词必须是列表：' + str(name))
        src = [str(x).strip() for x in src if str(x).strip()]
        if count is not None:
            src = src[:count]
        new_kw = sep.join(src)
        if new_kw != card.get('keyword'):
            card['keyword'] = new_kw
            changed += 1

    style = preset.get('cardStyle') or {}
    if not isinstance(style, dict):
        fail('cardStyle 必须是对象')
    bad = sorted(set(style) - STYLE_KEYS - CARD_KEYS)
    if bad:
        fail('未知 cardStyle 字段：' + '、'.join(bad))
    deck.setdefault('cardStyle', {})
    for key, value in style.items():
        if key in STYLE_KEYS:
            deck['cardStyle'][key] = value
        for card in cards:
            card[key] = value
    if preset.get('syncCards'):
        for card in cards:
            for key in STYLE_KEYS:
                if key in deck['cardStyle']:
                    card[key] = deck['cardStyle'][key]

    version = preset.get('version')
    if version is not None:
        meta['version'] = str(version)

    print('牌组：%s · %d 张' % (args.deck, len(cards)))
    print('牌名：%s' % deck.get('name', ''))
    print('关键词：%s 个 · 已改 %d 张' % (count if count is not None else '原样', changed))
    if style:
        print('牌面参数：' + '、'.join('%s=%r' % (k, v) for k, v in style.items()))
    if version is not None:
        print('版本：%s' % meta.get('version'))
    if args.dry_run:
        return
    save_json(deck_path, deck)
    save_json(meta_path, meta)
    if args.no_build:
        return

    tool = os.path.join(BASE, 'tools', 'build_catalog.py')
    subprocess.run([sys.executable, tool, '--only', args.deck], check=True)
    subprocess.run([sys.executable, tool, '--check'], check=True)
    print('完成：packs/%s/%s.zip' % (args.deck, meta.get('version')))


if __name__ == '__main__':
    main()
