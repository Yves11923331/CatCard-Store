# -*- coding: utf-8 -*-
"""黑底金线牌组共用的极简线稿部件（紫薇星曜）。"""
import math

W, H = 1080, 1620
BLACK = '#0a0a0c'
GOLD = '#c9a35b'
GOLD_HI = '#e7c98a'
GOLD_DIM = '#8f7444'

# 北斗七星：天枢、天璇、天玑、天权、玉衡、开阳、摇光（以斗身为基准的相对坐标）
DIPPER = [(0, 0), (.18, 1.0), (1.16, 1.06), (1.38, .18),
          (2.38, .34), (3.2, .62), (4.24, .26)]


def document(title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<title>{title}</title>
<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#9c7c46"/><stop offset=".35" stop-color="{GOLD_HI}"/>
<stop offset=".62" stop-color="{GOLD}"/><stop offset="1" stop-color="#a2834e"/>
</linearGradient>
<radialGradient id="bg" cx=".5" cy=".42" r=".75">
<stop offset="0" stop-color="#101012"/><stop offset="1" stop-color="#060607"/>
</radialGradient>
<radialGradient id="halo" cx=".5" cy=".5" r=".5">
<stop offset="0" stop-color="{GOLD}" stop-opacity=".10"/>
<stop offset=".55" stop-color="{GOLD}" stop-opacity=".045"/>
<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="soft" cx=".5" cy=".5" r=".5">
<stop offset="0" stop-color="{GOLD_HI}" stop-opacity=".30"/>
<stop offset="1" stop-color="{GOLD_HI}" stop-opacity="0"/>
</radialGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{body}
</svg>
'''


def border(outer=5.2, inner_w=2.2, corner_w=4.5):
    inner = 58
    return '\n'.join((
        f'<rect x="42" y="42" width="{W-84}" height="{H-84}" rx="10" fill="none" stroke="url(#g)" stroke-width="{outer}"/>',
        f'<rect x="{inner}" y="{inner}" width="{W-2*inner}" height="{H-2*inner}" rx="6" fill="none" stroke="{GOLD}" stroke-width="{inner_w}" opacity=".62"/>',
        corner_marks(width=corner_w),
    ))


def corner_marks(inset=80, length=28, width=4.5):
    parts = []
    for sx in (1, -1):
        for sy in (1, -1):
            x = inset if sx == 1 else W - inset
            y = inset if sy == 1 else H - inset
            parts.append(f'<path d="M{x+sx*length} {y}H{x}V{y+sy*length}" fill="none" '
                         f'stroke="url(#g)" stroke-width="{width}" stroke-linecap="square"/>')
    return '\n'.join(parts)


def star4(cx, cy, R, sw=4.2, fill='none', r=None):
    r = R * 0.18 if r is None else r
    d = (f'M{cx:.1f} {cy-R:.1f} Q{cx+r*.5:.1f} {cy-r*.5:.1f} {cx+R:.1f} {cy:.1f} '
         f'Q{cx+r*.5:.1f} {cy+r*.5:.1f} {cx:.1f} {cy+R:.1f} '
         f'Q{cx-r*.5:.1f} {cy+r*.5:.1f} {cx-R:.1f} {cy:.1f} '
         f'Q{cx-r*.5:.1f} {cy-r*.5:.1f} {cx:.1f} {cy-R:.1f}Z')
    return f'<path d="{d}" fill="{fill}" stroke="url(#g)" stroke-width="{sw}" stroke-linejoin="round"/>'


def dipper_points(cx, cy, scale, rot=0.0):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for x, y in DIPPER:
        x -= 2.12
        y -= .62
        pts.append((cx + (x*ca - y*sa) * scale, cy + (x*sa + y*ca) * scale))
    return pts


def dipper(cx, cy, scale, rot=0.0, node=9.0, sw=4.6, refined=False):
    pts = dipper_points(cx, cy, scale, rot)
    d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    parts = [f'<path d="{d}" fill="none" stroke="url(#g)" stroke-width="{sw}" '
             f'stroke-linejoin="round" stroke-linecap="round" opacity=".92"/>']
    for i, (x, y) in enumerate(pts):
        if refined:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{node*3.2:.1f}" fill="url(#soft)"/>')
        if refined and i in (0, 6):
            parts.append(star4(x, y, node*2.7, sw=4.6))
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{node*.9:.1f}" fill="{GOLD_HI}"/>')
        elif refined:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{node*1.6:.1f}" fill="none" '
                         f'stroke="{GOLD}" stroke-width="2.8" opacity=".65"/>')
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{node:.1f}" fill="{GOLD}"/>')
        else:
            score = 1.25 if i in (0, 3) else 1.0
            fill = GOLD_HI if i in (0, 3) else GOLD
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{node*score:.1f}" fill="{fill}"/>')
    return '\n'.join(parts)
