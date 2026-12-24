# -*- coding: utf-8 -*-
"""紫薇星曜牌背。黑底金线重工星盘：二十八宿自角宿起顺时针，四正位对四组之首。1.4.1 起金线提亮加粗，补珠点内框与双轨星轨。"""
import math
import re

from goldline import H, W

# 牌背专用提亮版：牌面底图（tree.py）仍用 goldline 原有金线，只改牌背。
GOLD = '#d9b36b'
GOLD_HI = '#ffe6a9'

# 二十八宿通行次序（四方各七宿，自角宿起）
XIU = list('角亢氐房心尾箕斗牛女虚危室壁奎娄胃昴毕觜参井鬼柳星张翼轸')
DIPPER = [(0, 0), (.18, 1.0), (1.16, 1.06), (1.38, .18),
          (2.38, .34), (3.2, .62), (4.24, .26)]


def _document(title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<title>{title}</title>
<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#b99353"/><stop offset=".35" stop-color="{GOLD_HI}"/>
<stop offset=".62" stop-color="{GOLD}"/><stop offset="1" stop-color="#b79355"/>
</linearGradient>
<radialGradient id="bg" cx=".5" cy=".42" r=".75">
<stop offset="0" stop-color="#1a1820"/><stop offset="1" stop-color="#08080c"/>
</radialGradient>
<radialGradient id="halo" cx=".5" cy=".5" r=".5">
<stop offset="0" stop-color="{GOLD}" stop-opacity=".16"/>
<stop offset=".55" stop-color="{GOLD}" stop-opacity=".07"/>
<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="soft" cx=".5" cy=".5" r=".5">
<stop offset="0" stop-color="{GOLD_HI}" stop-opacity=".42"/>
<stop offset="1" stop-color="{GOLD_HI}" stop-opacity="0"/>
</radialGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{body}
</svg>
'''


def _thicken(svg, factor=1.24):
    return re.sub(r'stroke-width="([0-9]*\.?[0-9]+)"',
                  lambda m: f'stroke-width="{float(m.group(1)) * factor:.2f}"', svg)


def _star4(cx, cy, R, sw=3.2, fill='none', r=None, rot=0):
    r = R * .18 if r is None else r
    d = (f'M{cx:.1f} {cy-R:.1f} Q{cx+r*.5:.1f} {cy-r*.5:.1f} {cx+R:.1f} {cy:.1f} '
         f'Q{cx+r*.5:.1f} {cy+r*.5:.1f} {cx:.1f} {cy+R:.1f} '
         f'Q{cx-r*.5:.1f} {cy+r*.5:.1f} {cx-R:.1f} {cy:.1f} '
         f'Q{cx-r*.5:.1f} {cy-r*.5:.1f} {cx:.1f} {cy-R:.1f}Z')
    t = f' transform="rotate({rot} {cx} {cy})"' if rot else ''
    return f'<path d="{d}" fill="{fill}" stroke="url(#g)" stroke-width="{sw}" stroke-linejoin="round"{t}/>'


def _star8(cx, cy, R, sw=2.6):
    return _star4(cx, cy, R, sw=sw) + _star4(cx, cy, R * .52, sw=sw * .8, fill=GOLD_HI, rot=45)


def _spiral(cx, cy, r0, r1, turns, a0, cw=1, steps=46, sw=2.4, op=.8):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        r = r0 + (r1 - r0) * t
        a = math.radians(a0) + cw * t * turns * 2 * math.pi
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="url(#g)" stroke-width="{sw}" '
            f'stroke-linecap="round" opacity="{op}"/>')


def _dot(x, y, r, fill=GOLD, op=1):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" opacity="{op}"/>'


def _corner_filigree():
    p = []
    p.append('<path d="M 34 0 H 0 V 34" fill="none" stroke="url(#g)" stroke-width="6.4" stroke-linecap="square"/>')
    p.append('<path d="M 52 10 H 12 V 52" fill="none" stroke="#c9a35b" stroke-width="2.4" opacity=".85"/>')
    p.append('<path d="M 22 118 A 96 96 0 0 1 118 22" fill="none" stroke="url(#g)" stroke-width="3" opacity=".9"/>')
    p.append('<path d="M 52 132 A 80 80 0 0 1 132 52" fill="none" stroke="#c9a35b" stroke-width="1.8" opacity=".55"/>')
    p.append(_spiral(56, 24, 22, 4, 1.15, 90, 1, sw=2.8))
    p.append(_spiral(24, 56, 22, 4, 1.15, 0, -1, sw=2.8))
    p.append(_spiral(66, 66, 18, 3, 1.05, 225, 1, sw=2.6))
    p.append('<path d="M 98 40 C 118 54 138 74 154 96 C 164 110 160 128 146 130 C 136 131 128 122 130 112" '
             'fill="none" stroke="url(#g)" stroke-width="2.8" stroke-linecap="round"/>')
    p.append(_star8(168, 112, 13, sw=2.2))
    p.append(_dot(186, 132, 4, GOLD_HI))
    p.append(_dot(128, 26, 3.2, GOLD, .8))
    p.append(_dot(26, 128, 3.2, GOLD, .8))
    return '\n'.join(p)


def _corners():
    g = _corner_filigree()
    return '\n'.join((
        f'<g transform="translate(80 80)">{g}</g>',
        f'<g transform="translate({W-80} 80) scale(-1 1)">{g}</g>',
        f'<g transform="translate(80 {H-80}) scale(1 -1)">{g}</g>',
        f'<g transform="translate({W-80} {H-80}) scale(-1 -1)">{g}</g>',
    ))


def _beaded_inner():
    """内侧一圈珠点 + 细线，给外框补一层纹样。"""
    s = [f'<rect x="74" y="74" width="{W-148}" height="{H-148}" rx="6" '
         f'fill="none" stroke="{GOLD}" stroke-width="1.4" opacity=".52"/>']
    step = 28
    for x in range(118, W - 118 + 1, step):
        s.append(_dot(x, 82, 2.2, GOLD, .55))
        s.append(_dot(x, H - 82, 2.2, GOLD, .55))
    for y in range(118, H - 118 + 1, step):
        s.append(_dot(82, y, 2.2, GOLD, .55))
        s.append(_dot(W - 82, y, 2.2, GOLD, .55))
    return '\n'.join(s)


def _crest(y, flip=1):
    s = [f'<g transform="translate(540 {y}) scale(1 {flip})">']
    s.append(_star8(0, 0, 22, sw=2.4) + _dot(0, 0, 5.5, GOLD_HI))
    for side in (-1, 1):
        s.append(f'<path d="M {side*38} 0 C {side*74} 0 {side*96} -14 {side*122} -14 '
                 f'C {side*142} -14 {side*148} 0 {side*134} 8 C {side*124} 14 {side*112} 8 '
                 f'{side*114} -2 C {side*115} -8 {side*122} -10 {side*128} -8" '
                 f'fill="none" stroke="url(#g)" stroke-width="2.8" stroke-linecap="round"/>')
        s.append(_dot(side*164, -18, 3.4, GOLD, .85))
        s.append(_dot(side*184, -24, 2.2, GOLD, .6))
        s.append(_star4(side*206, -14, 8, sw=1.8, fill=GOLD))
    s.append('</g>')
    return '\n'.join(s)


def _ring(cx, cy):
    p = []
    p.append(f'<circle cx="{cx}" cy="{cy}" r="398" fill="none" stroke="#c9a35b" stroke-width="2" opacity=".45"/>')
    p.append(f'<circle cx="{cx}" cy="{cy}" r="354" fill="none" stroke="url(#g)" stroke-width="7.6"/>')
    p.append(f'<circle cx="{cx}" cy="{cy}" r="342" fill="none" stroke="#c9a35b" stroke-width="2.4" opacity=".7"/>')
    # 28 宿珠；四正位对准四组之首（角、斗、奎、井）
    for k in range(28):
        a = math.radians(-90 + k * 360 / 28)
        if k % 7 == 0:
            x1, y1 = cx + 356 * math.cos(a), cy + 356 * math.sin(a)
            x2, y2 = cx + 392 * math.cos(a), cy + 392 * math.sin(a)
            p.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                     f'stroke="url(#g)" stroke-width="5.4" stroke-linecap="round"/>')
            p.append(_star4(cx + 410 * math.cos(a), cy + 410 * math.sin(a), 12, sw=2.4, fill=GOLD_HI))
        else:
            p.append(_dot(cx + 368 * math.cos(a), cy + 368 * math.sin(a), 4.2, GOLD, .95))
    # 二十八宿名环
    p.append(f'<circle cx="{cx}" cy="{cy}" r="270" fill="none" stroke="#c9a35b" stroke-width="2.6" opacity=".7"/>')
    p.append(f'<circle cx="{cx}" cy="{cy}" r="248" fill="none" stroke="#c9a35b" stroke-width="1.8" opacity=".42"/>')
    for k, ch in enumerate(XIU):
        a = math.radians(-90 + k * 360 / 28)
        x, y = cx + 303 * math.cos(a), cy + 303 * math.sin(a)
        p.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central" '
                 f'transform="rotate({math.degrees(a)+90:.2f} {x:.1f} {y:.1f})" '
                 f'font-family="Noto Serif CJK SC" font-size="25" fill="{GOLD}" opacity=".9">{ch}</text>')
        a2 = a + math.pi / 28
        x1, y1 = cx + 332 * math.cos(a2), cy + 332 * math.sin(a2)
        x2, y2 = cx + 341 * math.cos(a2), cy + 341 * math.sin(a2)
        p.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                 f'stroke="#c9a35b" stroke-width="2" opacity=".55"/>')
    for k in range(24):
        a = math.radians(k * 15)
        r1, r2 = (252, 268) if k % 2 == 0 else (258, 268)
        p.append(f'<line x1="{cx+r1*math.cos(a):.1f}" y1="{cy+r1*math.sin(a):.1f}" '
                 f'x2="{cx+r2*math.cos(a):.1f}" y2="{cy+r2*math.sin(a):.1f}" '
                 f'stroke="#c9a35b" stroke-width="2.2" opacity=".6"/>')
    return '\n'.join(p)


def _dipper(cx, cy, scale, rot, node, sw):
    a = math.radians(rot)
    pts = []
    for x, y in DIPPER:
        x -= 2.12
        y -= .62
        pts.append((cx + (x * math.cos(a) - y * math.sin(a)) * scale,
                    cy + (x * math.sin(a) + y * math.cos(a)) * scale))
    d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    s = (f'<path d="{d}" fill="none" stroke="url(#g)" stroke-width="{sw+6}" '
         f'stroke-linejoin="round" stroke-linecap="round" opacity=".18"/>')
    s += (f'<path d="{d}" fill="none" stroke="url(#g)" stroke-width="{sw}" '
          f'stroke-linejoin="round" stroke-linecap="round" opacity=".97"/>')
    for i, (x, y) in enumerate(pts):
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{node*3.6:.1f}" fill="url(#soft)"/>'
        if i in (0, 6):
            s += _star8(x, y, node * 2.4, sw=3.2) + _dot(x, y, node * .82, GOLD_HI)
        elif i == 3:
            s += _star4(x, y, node * 2.1, sw=3.0) + _dot(x, y, node * .8, GOLD_HI)
        else:
            s += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{node*1.75:.1f}" fill="none" '
                  f'stroke="#c9a35b" stroke-width="2.6" opacity=".7"/>')
            s += _dot(x, y, node, GOLD)
    return s


def _dust(cx, cy):
    pts = [(-170, -120), (150, -150), (180, 100), (-130, 150), (-70, -180), (80, 175),
           (-190, 30), (195, -20), (-40, 185), (120, -190), (-160, -40), (160, 40),
           (-210, -160), (210, 160), (-10, -210), (20, 210)]
    s = []
    for i, (dx, dy) in enumerate(pts):
        s.append(_dot(cx + dx, cy + dy, 2.6 if i % 3 else 3.6, GOLD, .5 if i % 2 else .75))
    s.append(_star4(cx - 205, cy - 155, 9, sw=1.8, fill=GOLD))
    s.append(_star4(cx + 195, cy + 165, 8, sw=1.8, fill=GOLD))
    s.append(_star4(cx + 205, cy - 150, 7, sw=1.6, fill=GOLD))
    for k in range(18):
        a = math.radians(k * 20 + 17)
        r = 176 + (k % 3) * 26
        s.append(_dot(cx + r * math.cos(a), cy + r * math.sin(a),
                      1.7 if k % 2 else 2.2, GOLD, .34 if k % 2 else .5))
    return '\n'.join(s)


def draw():
    cx, cy = W // 2, H // 2
    body = [f'<circle cx="{cx}" cy="{cy}" r="470" fill="url(#halo)"/>']
    body.append(f'<rect x="42" y="42" width="{W-84}" height="{H-84}" rx="10" fill="none" '
                f'stroke="url(#g)" stroke-width="6.8"/>')
    body.append(f'<rect x="58" y="58" width="{W-116}" height="{H-116}" rx="6" fill="none" '
                f'stroke="#c9a35b" stroke-width="2.8" opacity=".65"/>')
    body.append(_beaded_inner())
    body.append(_corners())
    body.append(_crest(126, 1))
    body.append(_crest(1494, -1))
    body.append(_ring(cx, cy))
    body.append(f'<ellipse cx="{cx}" cy="{cy}" rx="214" ry="140" '
                f'transform="rotate(-28 {cx} {cy})" fill="none" stroke="{GOLD}" '
                f'stroke-width="1.8" opacity=".34"/>')
    body.append(f'<ellipse cx="{cx}" cy="{cy}" rx="214" ry="140" '
                f'transform="rotate(62 {cx} {cy})" fill="none" stroke="{GOLD}" '
                f'stroke-width="1.6" opacity=".22"/>')
    body.append(_dipper(cx, cy, 102, -24, 10.2, 6.4))
    body.append(_dust(cx, cy))
    body = '\n'.join(body).replace('#c9a35b', GOLD)
    return _document('紫薇星曜 · 二十八宿星盘', _thicken(body))
