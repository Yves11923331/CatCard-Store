"""生成有固定排字的牌图，可单独指定序号进行校样。"""

import sys, os, functools
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from art import *
from major import MAJ
from minor import MIN

ROOT = Path(__file__).resolve().parent
MAJOR = "愚者 魔术师 女祭司 皇后 皇帝 教皇 恋人 战车 力量 隐者 命运之轮 正义 倒吊人 死神 节制 恶魔 高塔 星星 月亮 太阳 审判 世界".split()
EN = "The Fool|The Magician|The High Priestess|The Empress|The Emperor|The Hierophant|The Lovers|The Chariot|Strength|The Hermit|Wheel of Fortune|Justice|The Hanged Man|Death|Temperance|The Devil|The Tower|The Star|The Moon|The Sun|Judgement|The World".split(
    "|"
)
ROMAN = "0 I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI".split()
SUITS = "权杖 圣杯 宝剑 星币".split()
SUITEN = "Wands Cups Swords Pentacles".split()
RANK = list("一二三四五六七八九十") + ["侍从", "骑士", "王后", "国王"]
RANKEN = "Ace Two Three Four Five Six Seven Eight Nine Ten Page Knight Queen King".split()


def names(i):
    if i < 22:
        return MAJOR[i], EN[i].upper(), ROMAN[i]
    s, n = divmod(i - 22, 14)
    return (
        SUITS[s] + RANK[n],
        (RANKEN[n] + " of " + SUITEN[s]).upper(),
        ("A 2 3 4 5 6 7 8 9 10 P Kn Q K".split()[n]),
    )


def accent(i):
    return [R, T, B, J][(i - 22) // 14] if i >= 22 else "#AE652A"


@functools.lru_cache(None)
def font(size):
    return ImageFont.truetype(
        os.getenv("PRISM_FONT", "/system/fonts/NotoSerifCJK-Regular.ttc"),
        size,
        index=int(os.getenv("PRISM_INDEX", "2")),
    )


def letters(img, txt, x, y, size, track=1, col=I, bold=0.5):
    k = img.width / 360
    f = font(round(k * size))
    d = ImageDraw.Draw(img)
    b = round(k * bold)
    widths = [f.getlength(ch) for ch in txt]
    top, bot = zip(*[(f.getbbox(ch)[1], f.getbbox(ch)[3]) for ch in txt])
    w = sum(widths) + (len(txt) - 1) * track * k
    if w > k * 310:
        raise ValueError((txt, w / k))
    px = x * k - w / 2
    py = y * k - (min(top) + max(bot)) / 2
    for ch, dx in zip(txt, widths):
        d.text((round(px), round(py)), ch, font=f, fill=col, stroke_width=b, stroke_fill=col)
        px += dx + track * k


def document(i):
    canvas.clear()
    counts.clear()
    (MAJ if i < 22 else MIN)[i]()
    if i >= 22:
        suit, num = divmod(i - 22, 14)
        expected = ["wand", "cup", "sword", "coin"][suit]
        assert counts == [expected] * (num + 1 if num < 10 else 1), (i, counts)
    # 牌号嵌入纸色拱顶。边线放在画内，保证轻微裁切仍能看清。
    p("M138 14Q146 15 150 28Q154 57 180 58Q206 57 210 28Q214 15 222 14Z", W)
    l(
        "M41 443H33Q19 443 19 427V78Q19 20 77 20H136Q143 20 145 30C154 74 206 74 215 30Q217 20 224 20H283Q341 20 341 78V427Q341 443 327 443H41",
        "#FDE4A0",
        1.22,
    )
    l("M151 22C160 66 200 66 209 22", "#CA903E", 1.18)
    for flip in [False, True]:
        g(180, 0, 1, 0, flip)
        # 细角花
        l("M-155 411Q-153 435 -128 437", "#FDE4A0", 1.3)
        sparkle(-147, 427, 5, W)
        end()
    return svg(canvas)


def label(im, i):
    cn, en, num = names(i)
    a = accent(i)
    letters(im, num, 180, 33, 22.7 if len(num) <= 2 else 17 if len(num) < 4 else 14.8, 0, I, 0.44)
    letters(im, cn, 180, 480, 34 if len(cn) < 4 else 32, 7 if len(cn) < 4 else 4, I, 0.86)
    letters(im, en, 180, 515, 11.8, 2.1, I, 0.25)
    k = im.width / 360
    d = ImageDraw.Draw(im)
    gold = "#C18736"
    for sign in [-1, 1]:
        x = 180 + sign * (31 + len(cn) * 18)

        def xy(xx, yy):
            return (int(k * xx), int(k * yy))

        def gem(x, y, w, h, fill):
            d.polygon(
                [
                    xy(x + xx * w, y + yy * h)
                    for xx, yy in (
                        (0, -1),
                        (0.26, -0.26),
                        (1, 0),
                        (0.26, 0.26),
                        (0, 1),
                        (-0.26, 0.26),
                        (-1, 0),
                        (-0.26, -0.26),
                    )
                ],
                fill=fill,
            )

        gem(x, 480, 9, 12, a)
        gem(x, 480, 3, 5, W)
        for side in (-1, 1):
            d.line(
                [xy(x + sign * 13, 480 + side * 2), xy(180 + sign * 144, 480)],
                fill=gold,
                width=max(1, round(0.7 * k)),
            )
        gem(180 + sign * 148, 480, 3, 4, gold)
    return im


def make(i, k=3):
    return label(tint(paint(document(i), k)), i)


def sheet(ids, out, w=300, n=4, k=2, bg="#d7cfbf"):
    ids = list(ids)
    h = w * 3 // 2
    gap = max(5, w // 22)
    img = Image.new("RGB", (n * (w + gap) + gap, ((len(ids) + n - 1) // n) * (h + gap) + gap), bg)
    for j, i in enumerate(ids):
        im = make(i, k) if isinstance(i, int) else Image.open(i)
        img.paste(
            im.resize((w, h), Image.Resampling.LANCZOS),
            (gap + (j % n) * (w + gap), gap + (j // n) * (h + gap)),
        )
    img.save(out, quality=94)


def back(k=3):
    canvas.clear()
    rect(0, 0, 360, 540, I)
    for rot in (0, 180):
        g(180, 270, 1, rot)
        # 弧角双线、日轮、两弯月和四种色带
        l("M-165 0V-211Q-165 -255 -121 -255H121Q165 -255 165 -211V0", G, 2.4)
        l("M-156 0V-207Q-156 -246 -117 -246H117Q156 -246 156 -207V0", T, 2.5)
        for t in [-1, 1]:
            g(0, 0, 1, 0, t == -1)
            p("M17 -229H101Q143 -229 143 -184V-137Q112 -215 17 -229", B)
            jewel(118, -207, 9, G)
            sparkle(87, -191, 7)
            p("M4 -207Q132 -195 139 -20L102 -61Q100 -137 4 -207", T)
            p("M9 -199Q108 -146 91 -62L66 -83Q76 -136 9 -199", M)
            moon(129, -50, 13, W, -28)
            poly(R, 0, -94, 124, 0, 148, 0, 0, -125)
            poly(G, 0, -76, 102, 0, 114, 0, 0, -86)
            end()
        sun(0, -173, 36, G, Y, 15)
        c(0, -173, 24, O)
        sparkle(0, -173, 19, W)
        for x, y, r in [
            (0, -228, 9),
            (0, -106, 6),
            (-126, -115, 6),
            (126, -115, 6),
            (72, -161, 5),
            (-72, -161, 5),
        ]:
            sparkle(x, y, r)
        end()
    g(180, 270)
    c(0, 0, 66, I)
    c(0, 0, 56, B, G, 2)
    star(0, 0, 77, Y, 8, 0.35)
    star(0, 0, 61, W, 8, 0.26)
    for i in range(8):
        g(0, 0, 1, i * 45 + 22.5)
        jewel(0, -42, 5, G)
        c(0, -51, 1.4, W)
        end()
    p("M-45 0Q0 -53 45 0Q0 53 -45 0", I)
    c(0, 0, 20, T)
    c(0, 0, 12, I)
    sparkle(0, 0, 9, W)
    end()
    im = paint(svg(canvas, True), k)
    # 下半张由上半张逐像素旋转，消除渲染器取整差异。
    half = im.height // 2
    im.paste(im.crop((0, 0, im.width, half)).transpose(Image.Transpose.ROTATE_180), (0, half))
    return im


def cover(k=3):
    # 商店以 144 × 216 显示缩略图。保留牌背的星芒与四色棱镜，标题独立排版。
    canvas.clear()
    rect(0, 0, 360, 540, I)
    for rot in (0, 180):
        g(180, 270, 1, rot)
        l("M-167 0V-214Q-167 -257 -124 -257H124Q167 -257 167 -214V0", G, 2.6)
        l("M-160 0V-212Q-160 -250 -122 -250H122Q160 -250 160 -212V0", T, 1.8)
        jewel(0, -232, 8)
        for flip in (False, True):
            g(0, 0, 1, 0, flip)
            l("M16 -232H104Q142 -232 142 -196", G, 1.5)
            sparkle(127, -220, 7)
            end()
        end()
    g(180, 284)
    c(0, 0, 133, N, G, 1.4)
    c(0, 0, 125, B)
    c(0, 0, 100, I, W, 1.4)
    for rot in (0, 180):
        g(0, 0, 1, rot)
        for flip in (False, True):
            g(0, 0, 1, 0, flip)
            p("M15 -151Q145 -132 149 -33Q116 -117 15 -151", T)
            p("M37 -143Q112 -125 136 -74Q100 -121 37 -143", M)
            poly(R, 0, -153, 151, 0, 125, 0, 0, -127)
            poly(O, 0, -153, 151, 0, 0, -140)
            poly(G, 0, -117, 115, 0, 105, 0, 0, -107)
            sparkle(120, -123, 10, W)
            sparkle(142, -99, 5, Y)
            moon(104, -66, 7.5, W, -32)
            end()
        end()
    c(0, 0, 72, B, G, 2)
    star(0, 0, 96, Y, 8, 0.36)
    star(0, 0, 77, W, 8, 0.26)
    p("M-53 0Q0 -60 53 0Q0 60 -53 0", I)
    c(0, 0, 23, T)
    c(0, 0, 15, I)
    sparkle(0, 0, 11, W)
    end()
    im = paint(svg(canvas, True), k)
    letters(im, "棱光塔罗", 180, 86, 55, 7, W, 1.15)
    letters(im, "PRISM TAROT", 180, 468, 23, 5, Y, 0.5)
    return im


def tint(im):
    # 保留平面色块，明暗变化仅作薄层罩染。使用低频明度表，控制无损 WebP 体积。
    import numpy as np

    px = np.array(im, dtype=np.uint8)
    k = im.width / 360
    r = px[: round(450 * k)]
    yy, xx = np.ogrid[: r.shape[0], : r.shape[1]]
    v = np.round(
        7.5 - 12.5 * (yy / r.shape[0]) - 3.5 * (xx / r.shape[1]) + 3 * np.sin(yy / r.shape[0] * pi)
    ).astype(np.int16)
    fg = np.logical_or(r[:, :, 0] != 255, r[:, :, 1] != 245)
    v[~fg] = 0
    for channel, bias in enumerate([1.45, 0.96, 0.29]):
        r[:, :, channel] = np.clip(
            r[:, :, channel].astype(np.int16) + np.rint(v * bias).astype(np.int16), 0, 255
        )
    return Image.fromarray(px)


if __name__ == "__main__":
    sheet(map(int, sys.argv[4:]), sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), k=3)
