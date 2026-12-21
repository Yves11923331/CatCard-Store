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


def _back_image(k):
    im = paint(svg(canvas, True), k)
    # 下半张由上半张逐像素旋转，消除渲染器取整差异。
    half = im.height // 2
    im.paste(im.crop((0, 0, im.width, half)).transpose(Image.Transpose.ROTATE_180), (0, half))
    return im


def back(k=3):
    canvas.clear()
    rect(0, 0, 360, 540, I)
    for rot in (0, 180):
        g(180, 270, 1, rot)
        # 外框沿用金线和松石绿，在长边以一枚金梭收口。
        l("M-166 0V-211Q-166 -256 -121 -256H121Q166 -256 166 -211V0", G, 2.2)
        l("M-158 0V-209Q-158 -248 -119 -248H119Q158 -248 158 -209V0", T, 1.8)
        for flip in (False, True):
            g(0, 0, 1, 0, flip)
            p("M158 -105L162 -74L158 -43L154 -74Z", G)
            poly(Y, 158, -105, 158, -74, 154, -74)
            poly(O, 158, -43, 158, -74, 162, -74)

            # 四角蓝色切面与两条向心弧带。末端和菱形外缘之间留出底色。
            p("M18 -232H103Q144 -232 144 -190V-136Q113 -214 18 -232Z", B)
            p("M18 -232H103Q144 -232 144 -190L118 -208Z", U)
            p("M118 -208L144 -190V-136Q130.05 -171.1 103.14 -194.05Z", shade(B, .30))
            l("M50 -239H112Q151 -239 151 -198V-162", light(G, .26), 1.1)
            jewel(118, -208, 9, G)
            sparkle(86, -191, 6.5)
            p("M14 -205C94 -191 132 -128 141 -20L110 -43C100 -124 77 -171 12 -192Z", T)
            p("M14 -205C94 -191 132 -128 141 -20L132 -44C122 -143 69 -183 14 -205Z", J)
            p("M14 -205C73 -195 114 -139 128 -74Q95 -170 14 -205Z", M)
            l("M46 -192Q107 -166 123 -88", light(M, .35), 1.3)
            p("M17 -180C65 -153 85 -131 98 -56L69 -78C64 -117 58 -138 16 -161Z", M)
            p("M17 -180C65 -153 85 -131 98 -56L83 -78Q72 -139 17 -180Z", T)
            l("M45 -157Q72 -132 79 -92", light(M, .62), 1.45)
            moon(120, -61, 10.5, W, -19)
            sparkle(132, -125, 6)
            sparkle(55, -110, 4.5, A)

            # 红色菱框的斜切面和金色内镶线沿同一组顶点向两侧展开。
            poly(R, 0, -121, 147, 0, 122, 0, 0, -96)
            poly(D, 0, -96, 122, 0, 134, 0, 0, -108)
            poly(O, 0, -121, 0, -108, 37, -78)
            poly(O, 147, 0, 134, 0, 105, -34)
            l("M20 -100L115 -24", light(R, .50), 1.15)
            poly(G, 0, -88, 113, 0, 104, 0, 0, -80)
            poly(Y, 0, -88, 0, -84, 108, 0, 113, 0)
            l("M11 -83L108 -8", G, 1.1)
            end()

        # 日轮和二色日芒，下方的菱形收尾呼应中央的八芒星。
        g(0, -178)
        for i in range(16):
            g(0, 0, 1, i * 22.5)
            r = 45 if i % 2 else 49
            p(f"M-4 -35L0 {-r}L4 -35Z", Y, I, 1.9)
            poly(Y, -4, -35, 0, -r, 4, -35)
            poly(G, 0, -35, 0, -r, 4, -35)
            end()
        c(0, 0, 33, I)
        c(0, 0, 31, G, Y, 1.5)
        c(0, 0, 28.5, "none", light(Y, .58), 1.1)
        c(0, 0, 24, O)
        star(0, 0, 22, R, 8, .51)
        star(0, 0, 17.5, Y, 4, .26, 45)
        sparkle(0, 0, 17, W)
        end()
        sparkle(0, -237, 5.8, W)
        sparkle(0, -108, 6.3, W)
        end()

    # 八芒星的长短棱面分别对齐菱框的顶角和边心。
    g(180, 270)
    c(0, 0, 58, N, G, 1.6)
    c(0, 0, 54.5, B, U, 1.2)
    for i in range(8):
        g(0, 0, 1, i * 45 + 22.5)
        p("M0 -54L-11 -21H11Z", shade(B, .30))
        jewel(0, -42, 4.7, G)
        end()
    for i in range(8):
        g(0, 0, 1, i * 45)
        r = 51 if i % 2 else 70
        poly(Y, -10, -23, 0, -r, 10, -23, 0, 0)
        poly(G, 0, -r, 10, -23, 0, 0)
        poly(W, -7, -21, 0, 13 - r, 7, -21, 0, 0)
        end()
    p("M-45 0Q0 -54 45 0Q0 54 -45 0Z", I, Y, 1.3)
    c(0, 0, 20, T)
    for i in range(12):
        g(0, 0, 1, i * 30)
        poly(M, -5, -19, 0, -13, 5, -19)
        end()
    c(0, 0, 12.5, I, A, 1.1)
    sparkle(0, 0, 8, W)
    end()
    return _back_image(k)


def cover(k=3):
    # 商店封面保留初版无字牌背，不随新版牌背改动。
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
    return _back_image(k)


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
