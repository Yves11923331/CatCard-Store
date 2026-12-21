# -*- coding: utf-8 -*-
"""紫薇星曜牌背。黑底金线北斗：环外 28 颗宿珠对应二十八张牌。"""
import math

from goldline import GOLD, GOLD_HI, H, W, border, dipper, document


def draw():
    cx, cy = W // 2, H // 2
    body = [border(outer=6.6, inner_w=3.0, corner_w=5.6)]
    # 极淡暖光，给黑底一点纵深
    body.append(f'<circle cx="{cx}" cy="{cy}" r="400" fill="url(#halo)"/>')
    # 主环 + 细内环
    body.append(f'<circle cx="{cx}" cy="{cy}" r="330" fill="none" stroke="url(#g)" stroke-width="8.2"/>')
    body.append(f'<circle cx="{cx}" cy="{cy}" r="317" fill="none" stroke="{GOLD}" stroke-width="3" opacity=".62"/>')
    # 环外 28 颗宿珠；四个正位换成短刻线，再接一颗小星
    for k in range(28):
        a = math.radians(-90 + k * 360 / 28)
        if k % 7 == 0:
            x1, y1 = cx + 340 * math.cos(a), cy + 340 * math.sin(a)
            x2, y2 = cx + 380 * math.cos(a), cy + 380 * math.sin(a)
            body.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                        f'stroke="url(#g)" stroke-width="7" stroke-linecap="round"/>')
            body.append(f'<circle cx="{cx + 394*math.cos(a):.1f}" cy="{cy + 394*math.sin(a):.1f}" '
                        f'r="7" fill="{GOLD_HI}"/>')
        else:
            x, y = cx + 347 * math.cos(a), cy + 347 * math.sin(a)
            body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.2" fill="{GOLD}" opacity=".95"/>')
    # 北斗：连线 + 天枢/摇光四芒星
    body.append(dipper(cx, cy, 128, rot=-24, node=11.5, sw=7, refined=True))
    return document('紫薇星曜 · 北斗', '\n'.join(body))
