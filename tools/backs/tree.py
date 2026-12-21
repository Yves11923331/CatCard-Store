# -*- coding: utf-8 -*-
"""紫薇星曜共用牌面底图。黑底金线北斗，文字由猫卡排在 40% 与 60%。"""
from goldline import GOLD, GOLD_HI, border, dipper, document


def draw():
    body = [border()]
    # 顶部北斗
    body.append(dipper(540, 290, 74, rot=-10, node=6.4, sw=3.8))
    # 底部细线与星环
    body.append(f'<path d="M 200 1340 A 430 430 0 0 1 880 1340" fill="none" '
                f'stroke="{GOLD}" stroke-width="2" opacity=".32"/>')
    body.append(f'<line x1="410" y1="1440" x2="670" y2="1440" stroke="{GOLD}" stroke-width="2.6" opacity=".75"/>')
    body.append(f'<circle cx="540" cy="1440" r="16" fill="none" stroke="{GOLD}" stroke-width="2" opacity=".8"/>')
    body.append(f'<circle cx="540" cy="1440" r="7.5" fill="{GOLD_HI}"/>')
    return document('紫薇星曜 · 牌面底图', '\n'.join(body))
