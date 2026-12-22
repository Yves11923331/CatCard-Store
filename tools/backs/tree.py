# -*- coding: utf-8 -*-
"""紫薇星曜分组牌面。黑底金线：北斗、南斗、中天、辅星、煞星、禄马、四化。
牌名与关键词仍由猫卡排在 40% 与 60%，这里只画上方徽记、类别文字和底部星环。"""
import math

from goldline import GOLD, GOLD_HI, border, document, star4


def _line(x1, y1, x2, y2, sw=3, op=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="url(#g)" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'


def _poly(points, r=8.5, sw=4.6, hi=()):
    d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in points)
    s = f'<path d="{d}" fill="none" stroke="url(#g)" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" opacity=".95"/>'
    for i, (x, y) in enumerate(points):
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*(1.25 if i in hi else 1)}" fill="{GOLD_HI if i in hi else GOLD}"/>'
    return s


def _stars(raw, cx, cy, scale, rot, mid):
    a = math.radians(rot)
    pts = []
    for x, y in raw:
        x -= mid[0]
        y -= mid[1]
        pts.append((cx + (x*math.cos(a) - y*math.sin(a))*scale,
                    cy + (x*math.sin(a) + y*math.cos(a))*scale))
    return pts


def north(cx, cy):
    raw = [(0, 0), (.18, 1.0), (1.16, 1.06), (1.38, .18), (2.38, .34), (3.2, .62), (4.24, .26)]
    return _poly(_stars(raw, cx, cy, 80, -16, (2.12, .62)), r=8.5, sw=4.6, hi=(0, 6))


def south(cx, cy):
    # 南斗六星：斗身四星 + 斗柄两星，方向与北斗相反
    raw = [(4.4, 0), (4.15, 1.0), (3.15, 1.08), (2.9, .22), (2.0, .42), (1.3, .15)]
    return _poly(_stars(raw, cx, cy, 80, 10, (2.7, .6)), r=8.5, sw=4.6, hi=(0, 5))


def sun(cx, cy):
    s = [f'<circle cx="{cx}" cy="{cy}" r="80" fill="none" stroke="url(#g)" stroke-width="4.6"/>']
    for k in range(12):
        a = math.radians(k * 30)
        r1, r2 = 100, (132 if k % 2 == 0 else 120)
        s.append(_line(round(cx+r1*math.cos(a), 1), round(cy+r1*math.sin(a), 1),
                       round(cx+r2*math.cos(a), 1), round(cy+r2*math.sin(a), 1), 3.8))
    s.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="{GOLD_HI}"/>')
    return '\n'.join(s)


def moon(cx, cy):
    d = (f'M {cx+62} {cy-84} A 104 104 0 1 0 {cx+62} {cy+84} '
         f'A 126 126 0 1 1 {cx+62} {cy-84} Z')
    return f'<path d="{d}" fill="none" stroke="url(#g)" stroke-width="4.6" stroke-linejoin="round"/>'


def aux(cx, cy):
    s = [star4(cx, cy, 96, sw=4.4),
         f'<circle cx="{cx}" cy="{cy}" r="142" fill="none" stroke="{GOLD}" stroke-width="1.8" opacity=".5"/>']
    for dx in (-172, 172):
        s.append(f'<circle cx="{cx+dx}" cy="{cy}" r="8.5" fill="{GOLD}"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{GOLD_HI}"/>')
    return '\n'.join(s)


def sha(cx, cy):
    s = [f'<circle cx="{cx}" cy="{cy}" r="90" fill="none" stroke="url(#g)" stroke-width="4.6" '
         f'stroke-dasharray="205 50" transform="rotate(-70 {cx} {cy})"/>']
    s.append(_line(cx-64, cy+66, cx+64, cy-66, 5))
    for dx, dy in ((0, -124), (0, 124)):
        s.append(star4(cx+dx, cy+dy, 20, sw=3.2, fill=GOLD))
    return '\n'.join(s)


def coin(cx, cy):
    s = [f'<circle cx="{cx}" cy="{cy}" r="88" fill="none" stroke="url(#g)" stroke-width="4.6"/>',
         f'<rect x="{cx-34}" y="{cy-34}" width="68" height="68" fill="none" stroke="url(#g)" stroke-width="4.2"/>',
         f'<circle cx="{cx}" cy="{cy}" r="11" fill="{GOLD_HI}"/>']
    for dx in (-132, 132):
        s.append(f'<circle cx="{cx+dx}" cy="{cy}" r="8" fill="{GOLD}"/>')
    return '\n'.join(s)


def comet(cx, cy):
    s = [star4(cx-38, cy-12, 62, sw=4.2, fill=GOLD_HI)]
    for d in ('M 30 34 Q 88 46 150 94', 'M 18 50 Q 70 70 120 128', 'M 4 66 Q 44 88 84 150'):
        s.append(f'<path d="{d}" fill="none" stroke="url(#g)" stroke-width="4" stroke-linecap="round" '
                 f'opacity=".9" transform="translate({cx} {cy})"/>')
    return '\n'.join(s)


def sihua(cx, cy):
    s = [f'<circle cx="{cx}" cy="{cy}" r="34" fill="none" stroke="url(#g)" stroke-width="4.2"/>',
         star4(cx, cy, 16, sw=2.6, fill=GOLD_HI)]
    for k in range(4):
        a = math.radians(-90 + k * 90)
        x1, y1 = cx + 46 * math.cos(a), cy + 46 * math.sin(a)
        x2, y2 = cx + 94 * math.cos(a), cy + 94 * math.sin(a)
        s.append(_line(round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1), 4))
        x, y = cx + 118 * math.cos(a), cy + 118 * math.sin(a)
        s.append(f'<rect x="{x-20:.1f}" y="{y-20:.1f}" width="40" height="40" fill="none" '
                 f'stroke="url(#g)" stroke-width="4" transform="rotate(45 {x:.1f} {y:.1f})"/>')
    return '\n'.join(s)


EMBLEM = {'north': north, 'south': south, 'sun': sun, 'moon': moon, 'aux': aux,
          'sha': sha, 'coin': coin, 'comet': comet, 'sihua': sihua}
LABEL = {'north': '北斗主星', 'south': '南斗主星', 'sun': '中天主星', 'moon': '中天主星',
         'aux': '辅星', 'sha': '煞星', 'coin': '禄马', 'comet': '禄马', 'sihua': '四化'}


def _face(kind):
    body = [border(), EMBLEM[kind](540, 255)]
    body.append(f'<text x="540" y="468" text-anchor="middle" font-family="Noto Serif CJK SC" '
                f'font-size="58" font-weight="600" letter-spacing="8" fill="{GOLD_HI}">{LABEL[kind]}</text>')
    body.append(f'<path d="M 200 1340 A 430 430 0 0 1 880 1340" fill="none" '
                f'stroke="{GOLD}" stroke-width="2" opacity=".32"/>')
    body.append(f'<line x1="410" y1="1440" x2="670" y2="1440" stroke="{GOLD}" stroke-width="2.6" opacity=".75"/>')
    body.append(f'<circle cx="540" cy="1440" r="16" fill="none" stroke="{GOLD}" stroke-width="2" opacity=".8"/>')
    body.append(f'<circle cx="540" cy="1440" r="7.5" fill="{GOLD_HI}"/>')
    return document('紫薇星曜 · ' + LABEL[kind], '\n'.join(body))


def draw_faces():
    return {kind: _face(kind) for kind in EMBLEM}
