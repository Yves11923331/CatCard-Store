"""棱光塔罗 · 360 × 540 矢量画板。所有物件围绕自身基准点定位。"""

import io, math
from math import sin, cos, pi, radians
import cairosvg
from PIL import Image

# 孔雀蓝、朱砂、琥珀、藕紫和松石。W 是纸色。
W = "#FFF5DB"
I = "#16213F"
N = "#263667"
B = "#345AD2"
U = "#5E88EB"
L = "#ABDBF4"
T = "#139994"
J = "#10605F"
M = "#74D6B2"
V = "#C2E8B5"
A = "#93DEDC"
G = "#FFBB32"
Y = "#FFDE69"
O = "#F57928"
R = "#ED4738"
D = "#A42D4E"
H = "#612D56"
P = "#F8A5A9"
F = "#F9C388"
K = "#E68B59"
E = "#A5573F"
Z = "#8462CC"
Q = "#B9ACF3"


def add(s):
    canvas.append(s)


canvas = []
counts = []


def p(d, f="none", s="none", w=1):
    add(f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}"/>')


def l(d, s, w=2):
    p(d, "none", s, w)


def poly(f, *a):
    p("M" + " ".join(map(str, a)) + "Z", f)


def rect(x, y, w, h, f, r=0):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}"/>')


def c(x, y, r, f, s="none", w=1):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{w}"/>')


def oval(x, y, rx, ry, f):
    add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}"/>')


def g(x=0, y=0, z=1, a=0, flip=False):
    add(f'<g transform="translate({x} {y}) rotate({a}) scale({-z if flip else z} {z})">')


def end():
    add("</g>")


def at(fn, x, y, z=1, a=0, flip=False, *args):
    g(x, y, z, a, flip)
    fn(*args)
    end()


def sky(col):
    # 天顶向地平线过渡，保留风景和人物的硬边。
    zenith, horizon = {
        I: ("#0A1332", "#343D76"),
        N: ("#182658", "#4860A4"),
        B: ("#203B9A", "#659DFF"),
        A: ("#62C9D3", "#D8F4D9"),
        Q: ("#9B8EE8", "#FAD5DB"),
        V: ("#97D8B1", "#FFF1A8"),
        L: ("#86BBF1", "#E6F9E5"),
        Y: ("#FFCE48", "#FFF1A5"),
        O: ("#E94F31", "#FFD673"),
        F: ("#FDA764", "#FFE3A9"),
        P: ("#F37C88", "#FFDCAD"),
        J: ("#0B424F", "#218684"),
    }.get(col, (shade(col, 0.14), light(col, 0.26)))
    add(
        f'<defs><linearGradient id="sky" x1="0" x2="0" y1="0" y2="1">'
        f'<stop stop-color="{zenith}"/><stop offset=".44" stop-color="{col}"/>'
        f'<stop offset=".82" stop-color="{horizon}"/></linearGradient></defs>'
    )
    rect(0, 0, 360, 470, "url(#sky)")


def sparkle(x, y, r, f=W, a=0):
    g(x, y, r / 10, a)
    p("M0 -12Q1 -1 9 0Q1 1 0 12Q-1 1 -9 0Q-1 -1 0 -12Z", f)
    end()


def stars(pts, col=W):
    for x, y, r in pts:
        sparkle(x, y, r, col)


def radial(x, y, r, n, col, inner=0, rot=0, width=None):
    for i in range(n):
        g(x, y, 1, i * 360 / n + rot)
        t = (width or 0.35) * pi / n
        poly(
            col,
            -inner * sin(t),
            -inner * cos(t),
            -r * sin(t),
            -r * cos(t),
            r * sin(t),
            -r * cos(t),
            inner * sin(t),
            -inner * cos(t),
        )
        end()


def sun(x, y, r, f=G, ray=None, n=16):
    if ray:
        radial(x, y, r * 1.35, n, ray, r * 1.06, 0, 0.19)
        for t in range(n):
            g(x, y, 1, 360 * (t + 0.5) / n)
            c(0, -r * 1.13, r * 0.023, ray)
            end()
    c(x, y, r, f)
    if r > 34:
        if r >= 48:
            # 日轮内沿的长短金刻度。与封面共用的小日轮不加纹。
            for i in range(48):
                g(x, y, r / 100, i * 7.5)
                l(
                    "M0 -89V-83" if i % 4 == 0 else "M0 -89V-87",
                    light(f, 0.74) if f != W else light(G, 0.35),
                    1.13 if i % 4 else 1.7,
                )
                end()
        c(x, y, r * 0.917, "none", light(f) if f != W else Y, 1.4)
        c(x, y, r * 0.96, "none", light(f, 0.65) if f != W else G, 0.9)


def moon(x, y, r, f=W, a=-25):
    g(x, y, r / 50, a)
    p("M24 -44A50 50 0 1 0 24 44A47 47 0 0 1 24 -44Z", f)
    end()


def jewel(x, y, r, f=G):
    g(x, y, r / 10)
    poly(f, 0, -13, 8, 0, 0, 13, -8, 0)
    poly(light(f, 0.65), 0, -13, 0, 0, -8, 0)
    poly(shade(f, 0.36), 0, 13, 0, 0, 8, 0)
    end()


def star(x, y, r, col=Y, n=8, k=0.37, a=0):
    v = []
    for j in range(2 * n):
        t = radians(a) + j * pi / n
        u = r * (k if j % 2 else 1)
        v.extend([round(x + u * sin(t), 2), round(y - u * cos(t), 2)])
    poly(col, *v)


def cloud(x, y, z=1, f=W, flip=False):
    g(x, y, z, 0, flip)
    p("M-80 0Q-72 -12 -42 -10C-38 -30 -19 -33 -7 -28C6 -74 72 -59 66 -19Q91 -21 96 0Z", f)
    p("M-80 0Q-60 -7 -28 -5Q15 -4 22 -24Q55 -13 77 -10L96 0Z", blend(f, L, 0.25))
    l("M-31 -16Q-24 -28 -6 -24M-3 -19Q4 -53 36 -50Q55 -48 61 -31", blend(f, L, 0.42), 1.55)
    l("M-32 -3H24M48 -7H68", f, 2.1)
    rect(-106, 7, 90, 3.8, f, 2)
    rect(6, 7, 36, 3, f, 1.5)
    end()


def mountains(y=300, far=L, near=B, snow=W):
    g(0, y)
    poly(far, -10, 8, 46, -46, 82, -23, 151, -130, 218, -39, 260, -102, 380, 3, 380, 200, -10, 200)
    poly(near, 151, -130, 140, -66, 164, -62, 138, 54, 229, -19)
    poly(near, 260, -102, 259, -67, 289, -29, 260, -40, 307, 47, 380, 10)
    poly(blend(far, near, 0.38), 151, -130, 123, -46, 140, -66, 138, -16, 164, -62, 80, 32)
    poly(blend(far, near, 0.55), 46, -46, 27, 17, 48, -10, 121, 33)
    # 峰脊由朝向不同的折面相接。
    p("M151 -130L88 -8L122 -34L100 -7L144 -72Z M260 -102L224 -26L242 -35L251 -21Z", light(far, 0.26))
    p("M179 -86L218 -39L218 -4L204 -18L208 -41Z M260 -102L296 -70L335 -12L283 -51Z", blend(far, near, 0.62))
    l("M65 -23L81 -16L97 -36M318 -42L339 -22", light(far, 0.42), 1.6)
    if snow:
        poly(snow, 117, -77, 151, -130, 185, -84, 155, -96, 149, -81, 143, -97)
        poly(snow, 231, -59, 260, -102, 291, -75, 264, -85, 263, -70, 252, -78)
    l("M111 -54L95 -29M267 -56L311 -11M193 -53L213 -24", light(far), 1.6)
    end()


def hills(y=320, far=M, near=J):
    g(0, y)
    p("M0 -54Q95 -56 242 41L360 33V230H0Z", far)
    p("M360 -64C282 -47 116 38 0 33V230H360Z", near)
    p("M-5 132Q124 39 364 0V230H0Z", shade(near, 0.17))
    l("M-5 40C133 50 269 -32 355 -50M-5 51C128 54 277 -29 354 -42", light(near, 0.28), 1.75)
    for x, y0 in [(38, 79), (294, -14), (256, 0), (62, 62)]:
        g(x, y0)
        p("M-6 7L-12 -3L-2 2L0 -16L3 1L12 -7L6 4Z", light(near, 0.41))
        end()
    end()


def water(y, col=B, glint=A):
    rect(0, y, 360, 470 - y, col)
    for x, h, w in [
        (31, 16, 58),
        (14, 24, 44),
        (178, 8, 76),
        (270, 31, 76),
        (288, 40, 23),
        (74, 60, 55),
        (45, 69, 55),
        (210, 81, 84),
        (124, 111, 53),
        (236, 124, 80),
        (23, 134, 56),
        (300, 150, 30),
    ]:
        rect(x, y + h, w, 2.7, glint, 2)
        rect(x + 12, y + h + 5, w * 0.51, 1.8, blend(col, glint, 0.65), 1)
    for i in range(3):
        g(0, y + 42 + i * 56)
        l("M-5 15Q30 -8 75 4T186 2T297 -7T388 -10", light(col, 0.21), 2.2)
        end()
    g(0, y)
    p("M0 0H360V6L264 4L278 6L157 5L192 3L36 6L62 4H0Z", blend(col, glint, 0.38))
    for dx, dy in [(10, 41), (122, 21), (210, 51), (44, 106), (255, 113)]:
        g(dx, dy)
        p("M0 0L21 -3H39L20 0L33 1L13 3L15 0Z", blend(col, glint, 0.35))
        l("M35 3H42M51 0H63", glint, 1.35)
        end()
    end()
    for x, h in [(74, 14), (268, 83), (106, 65)]:
        sparkle(x, y + h, 5, W)


def ripple(x, y, r, f=W):
    g(x, y, r / 100)
    l("M-39 -8C-153 -3 -48 19 50 8M14 -10Q125 -6 58 3M-34 2Q-4 9 33 1", f, 3.8)
    end()


def leaf(x, y, h, a, f=J, line=None):
    g(x, y, h / 60, a)
    p("M0 0Q-31 -26 0 -60Q24 -22 0 0", f)
    p("M0 0Q-6 -26 0 -60Q24 -22 0 0", light(f, 0.17))
    if line or h >= 37:
        l("M0 0Q-4 -24 -1 -48", line or light(f, 0.5), 1.6)
        if h >= 45:
            l("M-1 -11L-10 -22M-2 -21L-10 -32M-2 -31L-8 -40M-1 -16L7 -25M-2 -26L8 -37", line or light(f, 0.39), 1.02)
    end()


def branch(x, y, z=1, a=0, f=M, f2=J, flip=False):
    g(x, y, z, a, flip)
    l("M0 0Q-4 -80 2 -137", f2, 3)
    for i in range(4):
        for d in (-1, 1):
            leaf(d, -14 - 28 * i, 63 - i * 8, (58 - i * 5) * d, f if d < 0 else f2)
    leaf(2, -121, 44, 0, f)
    end()


def garden(y=455, f=J, f2=T):
    for x, s in [(18, 1), (342, -1)]:
        for i in range(3):
            leaf(x + s * i * 8, y, 110 - 18 * i, (-6 + 31 * i) * s, f if i % 2 == 0 else f2)


def bloom(x, y, z=1, f=W, heart=G, n=6):
    g(x, y, z)
    for i in range(n):
        g(0, 0, 1, 360 * i / n)
        oval(0, -11, 7, 12, f)
        p("M0 -22Q6 -20 6 -12L3 -8L0 -13Z", blend(f, heart, 0.24))
        l("M0 -8V-14", blend(f, heart, 0.6), 1.55)
        end()
    c(0, 0, 7, heart)
    c(-1, -1, 3.7, light(heart, 0.45))
    for j in range(n):
        g(0, 0, 1, 360 * (j + 0.5) / n)
        c(0, -5.4, 0.96, shade(heart, 0.36))
        end()
    end()


def rose(x, y, z=1, f=R):
    g(x, y, z)
    c(0, 0, 17, f)
    p("M-16 -1Q-22 -16 -5 -15Q2 -23 12 -13Q23 -9 14 5L3 -7Z", f)
    p("M-12 8Q-11 -4 0 -6L-6 1L3 5Q-5 7 -12 8Z", shade(f, 0.15))
    p("M-16 0C-8 22 17 10 16 -9C24 7 6 22 -9 14Z", shade(f))
    l("M-14 -4C-8 -17 13 -10 8 0C3 10 -7 5 -4 0M-13 9Q-14 -7 4 -8M-5 15Q12 11 15 -4", light(f, 0.7), 2.3)
    end()


def bird(x, y, z=1, f=I, a=0):
    g(x, y, z, a)
    p("M-27 -7Q-8 -9 0 1Q8 -12 28 -12Q10 -6 0 10Q-9 0 -27 -7", f)
    end()


def castle(x, y, z=1, f=N, h=R):
    g(x, y, z)
    rect(-47, -38, 94, 58, f)
    for x in range(-44, 42, 11):
        rect(x, -43, 7, 6, f)
    rect(-46, -34, 91, 3, light(f, 0.29))
    for x in (-22, 16):
        rect(x, -22, 4, 10, light(f, 0.57), 2)
    for a, b in [(-40, -63), (31, -55), (0, -86)]:
        rect(a - 12, b, 24, 67, f)
        poly(h, a - 17, b, a, b - 29, a + 17, b)
        poly(shade(h), a, b - 28, a + 17, b, a, b)
        rect(a + 4, b, 8, 60, shade(f))
        rect(a - 3, b + 9, 6, 14, W, 3)
        rect(a - 10, b + 2, 20, 2, G)
    rect(-8, -16, 16, 36, I, 8)
    l("M-11 20V-7C-11 -24 11 -24 11 -7V20", light(f, 0.36), 1.9)
    l("M-52 -61H-28M19 -53H43M-12 -84H12", light(h, 0.26), 2)
    l("M0 -113V-137", I, 2)
    poly(R, 0, -136, 22, -131, 0, -125)
    end()


# 四种花色的几何结构固定，方便在小牌阵里数清件数
def coin(x, y, z=1, a=0):
    counts.append("coin")
    g(x, y, z, a)
    c(0, 0, 40, I)
    c(0, 0, 37.5, G)
    c(0, 0, 36.6, 'none', '#A14C24', 1.2)
    c(0, 0, 31, Y, O, 2)
    # 镜面在左上受光。弧边与星形分开，缩小后仍然能读出五角。
    p("M-29 6A29.6 29.6 0 0 1 6 -29Z", light(Y, 0.57))
    p("M29 -6A29.6 29.6 0 0 1 -6 29Z", G)
    l("M21 14Q17 21 11 23", Y, 1.5)
    for j in range(5):
        g(0, 0, 1, j * 72)
        p("M0 -28L6 -15L0 -20L-6 -15Z", light(G, 0.29))
        p("M0 -28V-20L6 -15Z", G)
        p("M0 22L4 26L0 29L-4 26Z", light(Y, 0.76))
        end()
    for i in range(24):
        g(0, 0, 1, i * 15)
        p('M-3.8 -33.8L0 -36.6L3.8 -33.8L0 -32Z', '#CB6220' if i % 2 else Y)
        l('M-3.8 -33.8L0 -36.6L2.4 -34.9', W, .82)
        c(0, -34.3, 1.05, W if i % 2 else O)
        end()
    pts = [(round(26 * sin(t * 4 * pi / 5), 2), round(-26 * cos(t * 4 * pi / 5), 2)) for t in range(5)]
    outline = "M" + " ".join("%s %s" % e for e in pts) + "Z"
    g(0, 1.7)
    l(outline, O, 4)
    end()
    l(outline, I, 4.3)
    l(outline, J, 3.1)
    for turn in range(5):
        g(0, 0, 1, turn*72)
        p('M0 -24L1 -18L-.9 -15Z M-14 -1L-18 5L-26 1Z', '#FFED94')
        l('M.1 -23L11 10', '#55BD9B', .9)
        l('M-5 -15Q0 -19 5 -15', '#BC5824', .8)
        end()
    for t in range(5):
        c(*pts[t], 2.35, J)
    c(0, 0, 6.2, '#B45322')
    c(0, 0, 5.1, W)
    c(0, 0, 4.2, T)
    sparkle(0, 0, 4, W)
    l("M-29 -15Q-22 -29 -9 -31", W, 1.7)
    end()


def cup(x, y, z=1, a=0, flip=False):
    counts.append("cup")
    g(x, y, z, a, flip)
    for t in [-1, 1]:
        g(0, 0, 1, 0, t < 0)
        l("M29 -19C57 -28 42 3 19 4", I, 7)
        l("M29 -19C57 -28 42 3 19 4", G, 4.6)
        l("M34 -20Q46 -23 43 -14", W, 1.4)
        end()
    p("M-33 -31H33Q31 3 5 10V25Q6 29 24 31L26 36H-26L-24 31Q-6 29 -5 25V10Q-31 4 -33 -31", G, I, 2.4)
    p("M-27 -23H0V5Q-21 1 -27 -23", Y)
    p("M28 -22Q24 1 7 4Q17 -4 18 -22", O)
    p("M-25 -22L-15 -22L-21 -15Z M-15 -4L-5 -21H3L-8 -1Z", light(Y, 0.51))
    rect(-35.8, -35.2, 71.6, 9, I, 3.2)
    rect(-35, -34, 70, 7, W, 3)
    rect(-30.5, -32.6, 61, 2.5, O, 1.2)
    rect(-27, -32.6, 23, 1.2, Y, 0.6)
    p("M-34 -29H34L31 -27H-31Z", Y)
    rect(-31, -28, 62, 3, O)
    l("M-24 -20Q-19 -5 -12 -3M-3 11V25Q-4 30 -18 33", W, 1.9)
    l("M-27 -14Q-19 -10 0 -12Q21 -11 29 -16", O, 1.8)
    for j in [-18, -13, 13, 18]:
        c(j, -16.5, 1.55, W)
    jewel(0, -11, 11, O)
    jewel(0, -11, 8, B)
    c(0, 17, 6, O)
    c(-1, 16, 3.5, Y)
    p("M5 11L5 25L17 30L1 27Z", O)
    l("M-21 31H-5", W, 1.7)
    rect(-22, 32, 44, 2, O)
    for side in (False, True):
        g(0, 0, 1, 0, side)
        p("M13 -9L22 -11L16 -6Z M8 2L12 -6L15 -4Z", light(Y, 0.72))
        l("M7 7Q22 3 27 -8", R, 1.2)
        l("M8 29L16 30", Y, 1.35)
        end()
    l("M-4 8H4M-4 24H4", D, 1.35)
    # 珐琅口沿、贝壳形锤纹与镂空卷耳。
    for mirrored in (False, True):
        g(0, 0, 1, 0, mirrored)
        p('M6 -24H30L28 -19H8Z', '#983551')
        for x in (11, 17, 23):
            p(f'M{x-2.7} -21.6l2.7 -2.1l2.7 2.1l-2.7 2.1Z', Y)
        l('M10 -10Q19 -11 26 -15Q21 -4 8 2L17 -7Z', '#B34F22', 1)
        l('M10 -9Q17 -8 21 -11M6 5Q22 1 27 -11', W, 1.15)
        l('M31 -15C42 -22 42 -8 36 -11Q34 -12 36 -15', I, 3.2)
        l('M31 -15C42 -22 42 -8 36 -11Q34 -12 36 -15', Y, 1.45)
        end()
    p('M0 -24L9 -11L0 2L-9 -11Z', '#773454', W, .85)
    jewel(0,-11,7.3,B)
    p('M0 -18L-4 -10L0 -12L4 -11Z', A)
    l('M-5 10H5M-5 23H5M-19 34H19', '#74384A', 1.1)
    end()


def sword(x, y, z=1, a=0, h=150):
    counts.append("sword")
    g(x, y, z, a)
    p(f"M-10 33V{53-h}L0 {30-h}L10 {53-h}V33Z", W, I, 2.6)
    poly(L, 0, 34, 0, 35 - h, 8, 54 - h, 8, 34)
    rect(-5, 29, 10, 40, I, 3)
    l(f"M1 30V{60-h}", U, 1.2)
    # 同一切面在不同长度的剑上与剑尖保持距离。
    l(f"M-6 26V{51-h}", "#F8FDFF", 2)
    p(f"M0 {35-h}L8 {54-h}L0 {65-h}Z", light(L, 0.38))
    p("M0 24L-5 10L0 -10L5 10Z", U)
    p("M0 20L-3 10L0 1V20Z", W)
    l("M0 14V9M-7 21L-4 25M7 21L4 25", B, 1.1)
    poly("#F8FDFF", -8, 94 - h, 8, 78 - h, 8, 72 - h, -8, 88 - h)
    # 冰蓝剑脊，刃面保留连续的银色反射带。
    p(f'M1 {39-h}L6 {55-h}L3 -6L1 5Z', '#6099D7')
    l(f'M-7 {55-h}V21M7 {55-h}V21', '#FCFFFF', 1.3)
    p(f'M-7 {79-h}L7 {63-h}V{69-h}L-7 {85-h}Z', W)
    if h > 135:
        l(f'M0 {62-h}V-22M-3 -19L0 -26L3 -19L0 -12Z', '#29518B', 1)
        p('M0 -23L2 -19L0 -15L-2 -19Z', G)
    rect(-3, 34, 6, 36, D, 2)
    for yy in range(42, 65, 6):
        l(f"M-3 {yy}l6 -3", G, 1.7)
    p("M-31 39L-28 25L0 30L28 25L31 39L0 37Z", G, I, 2)
    p("M-29 37L-15 34L-6 36Z M29 37L15 34L6 36Z", O)
    l("M-25 29L0 34L25 29", Y, 2.2)
    for j in (-24, 24):
        c(j, 32.5, 3, D)
        c(j - 0.4, 31.9, 1.4, W)
    l("M-17 31L-13 31.6M13 31.6L17 31", W, 1.45)
    c(0, 33, 7, B, I, 2)
    jewel(0, 33, 3.5, W)
    c(0, 70, 7, G, I, 2)
    c(-1, 69, 3.5, Y)
    for side in (False, True):
        g(0, 0, 1, 0, side)
        p('M7 31L19 29L14 33L19 36L7 35Z', '#9C412C')
        l('M8 33H13L17 30M20 35L23 37L28 35', W, 1.2)
        end()
    jewel(0, 70, 3.9, D)
    end()


def wand(x, y, z=1, a=0, h=188):
    counts.append("wand")
    g(x, y, z, a)
    g(0, -h / 2)
    rect(-7, -8, 14, h + 14, I, 7)
    rect(-5, -6, 10, h + 10, O, 5)
    rect(-4, 1, 3, h - 2, Y, 1)
    for t in (12, h - 16):
        rect(-7, t, 14, 7, D, 1)
        rect(-7, t + 1, 14, 1.3, Y)
        rect(-3, t + 2.3, 3, 4.5, R)
        c(3.4, t + 4.25, 1.18, Y)
        rect(-6, t + 9, 12, 2, I)
        rect(-6, t - 4, 12, 2, I)
    for t in [h * 0.32, h * 0.65]:
        l(f"M2 {t}q-3 9 0 15q3 -8 0 -15Z", R, 1.28)
    leaf(-4, 41, 33, -52, J, M)
    leaf(4, 27, 30, 44, T, V)
    leaf(1, -2, 18, 14, M)
    l("M-4 41L-13 36M4 27L11 21M1 -2L4 -13", V, 1.12)
    l("M-3 -2Q-2 -5 1 -4", W, 1.38)
    l("M-4 49L-14 44L-18 39M5 31L14 26", D, 1.7)
    leaf(-10, 45, 14, -100, M, W)
    p(f"M2 61L4 50L3 {h*.65-5}L1 {h*.45}Z", R)
    l(f"M-2 {h-38}l3 -6l2 3M-1 {h-29}l3 -5", G, 1.4)
    c(0.1, h - 2, 2.2, Y)
    # 杖芯两缕顺木纹的藤线，端箍为红铜包金。
    for y in range(31, int(h)-44, 38):
        l(f'M-3 {y}c7 9 7 14 2 22q-3 5 0 11', '#9F3D2E', 1.05)
        l(f'M-2 {y+4}q6 7 1 15', W, .82)
        p(f'M-3 {y+13}q-1 -5 2 -7q2 4 -2 7Z', '#AE4F25')
    for y in (15.5,h-12.5):
        g(0,y)
        p('M-7 0L0 -5L7 0L0 5Z', I, Y, .9)
        jewel(0,0,2.75,T)
        end()
    end()
    end()


def infinity(x, y, z=1, f=I, w=6):
    g(x, y, z)
    l("M0 0C-80 -99 -80 99 0 0S80 99 0 0Z", f, w)
    end()


def crown(x, y, z=1, f=G, a=0):
    g(x, y, z, a)
    p("M-27 4L-37 -29L-13 -13L0 -40L13 -13L37 -29L27 4Z", f, shade(f, 0.32), 1.1)
    p("M-27 -1L-32 -21L-9 -4L0 -34V0Z", Y)
    p("M0 -34L13 -9L32 -21L26 -1H0Z", blend(f, O, 0.46))
    rect(-29, 0, 58, 8, O, 2)
    rect(-29, 0, 58, 2, Y)
    for side in (False,True):
        g(0,0,1,0,side)
        p('M9 -5L17 -9L32 -23L24 -4Z', '#C04D27')
        l('M11 -4L29 -19L24 -5H15M3 -30L10 -13', W, 1.2)
        jewel(20,-8,3.5,T)
        end()
    p('M0 -34L4.5 -22L0 -16L-4.5 -22Z', '#A43832', W, .8)
    jewel(0, -7, 9, R)
    for x, y in [(-37, -29), (0, -40), (37, -29)]:
        c(x, y, 4.2, Y)
        c(x - 1, y - 1, 1.6, W)
    for x in [-22, -15, 15, 22]:
        c(x, 4, 1.5, W)
    end()


def wing(x, y, z=1, a=0, f=W, f2=L, flip=False):
    g(x, y, z, a, flip)
    p(
        "M0 0C-78 3 -70 -55 -154 -86Q-143 -47 -116 -34L-146 -43Q-127 -7 -93 1L-122 -4Q-94 32 -54 31L-77 37Q-48 59 0 45Z",
        f,
    )
    p("M0 14Q-39 13 -81 -26Q-61 7 -39 15L-75 10Q-52 29 -21 32L-39 39L0 42Z", f2)
    l("M-32 6Q-75 -6 -135 -67M-51 8Q-89 2 -127 -31M-41 24Q-71 22 -99 7", light(f2, 0.33), 2.1)
    # 初级飞羽顺着长翼铺开，覆羽在根部成列。
    high = light(f, 0.47)
    p("M-148 -79Q-123 -58 -113 -39L-133 -54Z M-139 -38L-104 -19L-121 -24Z M-114 0L-83 11L-99 10Z", high)
    l("M-113 -38Q-101 -20 -78 -11M-100 -4Q-87 3 -76 5M-81 19L-61 25M-65 39L-43 44", high, 1.24)
    for dx, dy, angle in [(-26, 18, 26), (-39, 11, 35), (-52, 2, 46), (-27, 30, 7), (-40, 26, 13), (-52, 21, 22)]:
        g(dx, dy, 1, angle)
        p("M0 0Q-5 7 -18 1Q-8 -2 0 0", blend(f, f2, 0.37))
        l("M-14 1L-5 1", high, 1)
        end()
    end()


# 侧脸以眼睛附近为中心，默认向右
def profile_neck(x, y, z, a, flip, skin, neck):
    """下颌随头转动，颈根固定在肩上。neck 可指定领口中心、左右半宽及前缘深度。"""
    sign = -1 if flip else 1
    t = radians(sign * a)

    def jaw(u, v):
        return u * cos(t) - v * sin(t), v * cos(t) + u * sin(t)

    def pt(xy):
        return f"{xy[0]:.3f} {xy[1]:.3f}"

    if neck is True:
        center, shoulder, half, depth = -5 - 0.28 * a * sign, 31, 13, 9
    else:
        cx, cy, width, drop = neck
        center, shoulder = sign * (cx - x) / z, (cy - y) / z
        half, depth = width / z, drop / z
    rear, front = center - half, center + half
    # 枕骨至肩的外缘稍向外张，喉部在下巴后方向内收。
    nape, throat = jaw(-17, 5), jaw(6, 18)
    rear_curve = f"Q{pt(jaw(-13, 16))} {rear+3} {shoulder-6} Q{rear+2} {shoulder-2} {rear} {shoulder}"
    front_curve = f"Q{front-4} {shoulder-4} {pt(throat)}"
    base = f"Q{center-2} {shoulder+depth*1.72} {front} {shoulder}"
    g(x, y, z, 0, flip)
    p(f"M{pt(nape)} {rear_curve} {base} {front_curve} Z", skin)
    low = blend(skin, E, 0.46)
    p(f"M{pt(jaw(-11,4))} Q{pt(jaw(-6,18))} {front} {shoulder} {front_curve} Z", low)
    if depth > 3:
        l(f"M{rear+3} {shoulder} Q{rear+5} {shoulder+2} {center-2} {shoulder+depth*.50}", light(skin, 0.33), 1.25)
    end()


def head(x, y, z=1, a=0, hair=I, skin=F, flip=False, style="wave", neck=True, gaze=None):
    g(x, y, z, a, flip)
    low = blend(skin, E, 0.45)
    glow = light(skin, 0.48)
    shine = light(hair, 0.24)
    if style == "long":
        p("M6 -37C-64 -46 -13 26 -90 65Q-45 100 6 55Z", hair)
        l("M-14 -11C-30 6 -33 57 -79 62M-9 4Q-23 62 -66 66M-8 25Q-12 59 -39 67", shine, 1.55)
    if style == "bun":
        c(-32, -26, 20, hair)
        l("M-35 -13Q-55 -23 -37 -40M-29 -14Q-41 -20 -34 -31", shine, 1.45)
        l("M-37 -9L-17 -36", G, 4)
        jewel(-36, -14, 4.2, R)
    if neck:
        end()
        profile_neck(x, y, z, a, flip, skin, neck)
        g(x, y, z, a, flip)
    p("M-23 -17Q-5 -43 21 -20Q24 -13 24 -5L30 5Q31 7 24 8L23 12L24 15L22 18Q22 28 11 26Q-1 24 -16 7Z", skin)
    p("M-18 -9L-8 3Q-3 15 10 26Q-7 22 -16 9Z", low)
    p("M-15 14C-28 10 -42 -1 -32 -23C-24 -44 14 -44 26 -21Q11 -13 -6 -7L-11 6Z", hair)
    if style in ("wave", "long"):
        p("M24 -21C5 -57 -23 -40 -46 -27Q-56 -22 -74 -26Q-61 -6 -37 -15Q-57 6 -73 3Q-43 26 -16 -3Z", hair)
        l("M-60 -20C-24 -11 -17 -52 14 -29M-59 5C-34 7 -14 -35 19 -24", shine, 1.65)
        l("M-57 -21Q-42 -16 -24 -30", G, 1.3)
    else:
        l("M-30 -12Q-21 -38 11 -29M-23 -6Q-10 -25 6 -24", shine, 1.7)
    p("M5 -30Q-18 -23 -17 3Q-15 -15 5 -19Z", shine)
    # 太阳穴、鬓角和颊骨保留同一侧的亮边。
    p("M-5 -10Q3 -17 21 -20L22 -15Q8 -16 -5 -10Z", blend(skin, E, 0.20))
    l("M-23 -3Q-21 -12 -13 -19M-26 -8L-24 -15", light(hair, 0.36), 1.15)
    p("M10 24Q14 25 21 19Q19 26 10 24Z", glow)
    if style in ("wave", "long"):
        l("M-40 -19Q-23 -31 -17 -32M-46 6Q-33 4 -20 -11", light(hair, 0.32), 1.24)
        p('M-64 -23C-32 -13 -11 -61 16 -31C-16 -52 -29 -9 -64 -23Z',light(hair,.21))
        l('M-61 9C-28 18 -9 -34 13 -23M-40 10Q-26 5 -19 -5', light(hair,.29), .95)
        l('M-33 -19Q-20 -33 -8 -34M-32 3L-22 -5', '#EAB171', .84)
    p('M-10 3Q-6 18 14 26L4 20Z',low)
    p('M20 -14L23 -4L19 -8L12 -10Z',glow)
    c(-11, 3, 6, skin)
    l("M-14 3Q-10 -1 -9 5", low, 1.3)
    c(-12, 10, 3, G)
    c(-12, 10, 1.4, W)
    l("M-12 12L-12 15", G, 1.2)
    jewel(-12, 16, 2.4, G)
    p("M5 -5Q15 -11 21 -6Q15 -7 6 -3Z", I)
    if gaze is None:
        p("M5 -2Q14 2 21 0Q16 5 11 3L6 4L9 2Z", I)
    else:
        p("M6 1Q11 -4 21 -1Q19 6 6 1Z", W)
        c(16.2, 0.65 + gaze, 2.77, I)
        c(16.9, -0.12 + gaze, 0.83, W)
        p("M5 0Q10 -5 22 -1Q14 -2 7 2L3 -1Z", I)
        l("M9 4Q13 6 17 4", low, 0.88)
    p("M10 6Q13 10 3 10Q-4 9 3 6Z", blend(skin, R, 0.29))
    p("M17 13L20 11L24 12L22 15Z", D)
    l("M24 -2L28 5", glow, 1.3)
    l('M22 7L24 8L26 7M20 16L22 16',low,.85)
    l('M2 6L4 5M6 7L7 6',glow,.88)
    end()


def face(x, y, z=1, hair=I, skin=F, beard=False, alert=False, neckline=None):
    g(x, y, z)
    low = blend(skin, E, 0.45)
    # 下巴前置，颈侧渐收后沿斜方肌展开，衣领与肩线共用同一基准。
    base = 35 if neckline is None else (neckline - y) / z
    p(f"M-11 12 Q-9 {base-4} -12.7 {base+.5} Q0 {base+16} 12.7 {base+.5} Q9 {base-4} 11 12Z", skin)
    p(f"M-10 18Q-9 25 0 31L11.14 {base-1.6}Q9 25 11 15Z", low)
    if neckline is not None:
        l(f"M-12.5 {base+1} Q0 {base+15} 12.5 {base+1}", G, 1.85)
        l(f"M-10 {base+1} Q-6 {base+4.8} -2 {base+5.4}", light(skin, 0.48), 1.1)
    p("M-28 7C-45 -53 42 -56 28 7Q0 41 -28 7", hair)
    l("M-26 -16Q-15 -35 1 -31M27 -17Q15 -33 8 -31", light(hair, 0.24), 1.7)
    p("M-24 -13Q-5 -14 0 -23Q11 -12 24 -14L22 8Q18 22 0 29Q-18 22 -22 8Z", skin)
    p("M-24 -13Q-17 18 2 28Q-17 24 -23 8Z", low)
    p('M-23 -13Q-6 -13 0 -22L9 -16Q-4 -18 -12 -11L-21 -9L-18 5Z',blend(skin,E,.28))
    p('M5 -13L18 -10L11 -9L4 -6Z M18 4L21 1L19 9L12 16Z',light(skin,.38))
    l('M-29 -10Q-25 -27 -6 -29M29 -10Q24 -26 11 -27', light(hair,.35), 1)
    for d in (-1, 1):
        g(0, 0, 1, 0, d < 0)
        oval(24, 5, 3.8, 5.4, skin)
        p("M4 -4Q11 -10 20 -5Q15 -6 5 -2Z", I)
        if alert:
            p("M5 1Q11 -5 20 0Q14 7 5 1Z", W)
            c(12, 0.7, 3.15, I)
            c(11, -0.3, 0.96, W)
            p("M4 1Q10 -5 21 -1L19 1Q11 -2 4 2Z", I)
            l("M8 4Q12 6 17 4", low, 1)
        else:
            p("M5 0Q12 4 21 -1L17 4Q11 6 5 0Z", I)
        l("M16 16L20 10", light(skin, 0.37), 1.1)
        l("M23 5Q26 1 26 6", low, 1.2)
        if not beard:
            oval(15, 8, 5.5, 2.6, blend(skin, R, 0.31))
        end()
    poly(low, 1, 1, -3, 11, 3, 11)
    l("M1 2L2 8", light(skin, 0.44), 1.1)
    if beard:
        p("M-24 4Q-15 23 0 12Q15 23 24 4Q27 35 0 56Q-27 35 -24 4", hair)
        l("M-16 20Q-11 34 -2 44M16 20Q13 32 5 38M-3 26L0 40", light(hair, 0.32), 1.45)
        h2 = light(hair, 0.23) if hair != W else "#DDAC73"
        p("M-22 11Q-16 19 -2 13L-11 19ZM22 11Q16 19 2 13L11 19Z", h2)
        l("M-21 18Q-15 38 0 50M20 21Q16 35 9 40M-4 24L0 35M5 24L3 41", h2, 1.1)
    p("M-6 16L-2 15L0 16L2 15L6 16Q0 22 -6 16", D if not beard else F)
    end()


def arm(x, y, ex, ey, hx, hy, col, skin=F, w=28, *, open_hand=False, mirror_hand=False):
    # 默认画到腕部，人物握持时按“手腕、器物、手指”的顺序分层。
    # 空手时，掌指沿前臂轴线伸出。
    def axis(x1, y1, x2, y2):
        length = math.hypot(x2 - x1, y2 - y1)
        g(x1, y1, w / 30, math.degrees(math.atan2(y2 - y1, x2 - x1)))
        return length * 30 / w

    s = axis(x, y, ex, ey)
    p(f"M0 -14Q{s*.28} -18 {s} -12L{s} 13Q{s*.40} 15 0 15C-20 15 -20 -12 0 -14", col)
    c(s, 0, 12.5, col)
    p(f"M-10 10Q{s*.37} 10 {s} 6L{s} 13Q{s*.4} 17 0 15Z", shade(col, 0.17))
    if col != skin:
        contour(f"M3 -11Q{s*.5} -12 {s*.9} -9", col, 1.35)
    end()
    s = axis(ex, ey, hx, hy)
    p(f"M0 -10Q{s*.4} -10 {s} -5L{s} 5Q{s*.6} 9 0 10Z", skin)
    p(f"M0 6L{s} 3V5Q{s*.5} 10 0 10Z", blend(skin, E, 0.38))
    if col != skin:
        q = s * 0.50
        p(f"M-8 -10Q6 -16 {q} -12V13Q4 19 -10 12Q-19 0 -8 -10", col)
        p(f"M-13 5Q-4 14 {q} 4V13Q-9 24 -13 5Z", shade(col, 0.23))
        rect(q - 5, -12, 5, 25, G)
        rect(q - 9, -12, 1.5, 26, light(G, 0.8))
        l(f"M{q-12} -7Q{q-19} -6 -6 -7", light(col, 0.30), 1.22)
        for t in (-6, 0, 6):
            c(q - 2.6, t, 1.3, Y if t else O)
    else:
        c(0, 0, 9, skin)
    c(s, 0, 5.1, skin)
    if open_hand:
        fingers(s, 0, a=180 if mirror_hand else 0, skin=skin, flip=mirror_hand)
    end()


def robe(x, y, z=1, col=B, shadow=N, accent=W, flip=False):
    g(x, y, z, 0, flip)
    p("M-10 0Q-51 -6 -61 36L-79 185L-119 242H111L62 136L47 36Q43 1 12 0Z", col)
    p("M-55 25Q-57 96 -20 98L-58 242H-120L-83 160Z", shadow)
    p("M26 31L34 126L83 242H23L3 102Z", shadow)
    p("M-33 113Q-63 203 -92 226L-50 214Z", light(shadow, 0.15))
    p("M-19 5L-33 71L-7 96L-28 87L-43 75Z", light(col, 0.18))
    p("M-7 67L-23 84L9 82L0 70Z", shade(col, 0.18))
    poly(accent, -34, 3, -12, -1, 1, 12, 17, -2, 36, 6, 0, 63)
    poly(G, -32, 7, 0, 61, 34, 8, 0, 77)
    l("M-23 17L0 52L24 15", Y, 2)
    jewel(0, 43, 11, R)
    p("M-50 86L39 79L47 94L-49 105Z", G)
    p("M-34 5L-7 43L-19 31L-40 12Z M36 9L19 38L10 47L31 6Z", light(accent, 0.40))
    l("M-25 28L-5 63M24 30L6 61", shade(G, 0.15), 1.15)
    p("M-21 106L-6 103L-12 147L-18 131L-29 177Z", shade(col, 0.12))
    p("M20 111L64 201L46 176L29 151Z", light(shadow, 0.10))
    l("M-47 89L38 82M-44 101L40 92", Y, 2.25)
    g(-4, 92, 1, -6)
    jewel(0, 0, 7, D)
    c(-13, 0, 1.8, W)
    c(13, 0, 1.8, W)
    for d in (-1, 1):
        l(f"M{d*19} -1h{d*13}", O, 1.27)
        for dx in (22, 28):
            c(d * dx, 2, 1.2, W)
    end()
    p("M-24 102L-14 102L-41 242H-65Z", accent)
    l("M-21 103Q-35 179 -53 239", G, 2.1)
    l("M4 108L-8 221M10 110L3 189M-36 104L-94 239M26 115L64 212", G, 1.55)
    for y in [142, 177, 212]:
        jewel(24 + (y - 142) * 0.24, y, 5, light(shadow, 0.53))
    end()


def throne(x, y, z=1, col=N, detail=G):
    g(x, y, z)
    rect(-105, 0, 210, 310, col, 18)
    c(0, 83, 98, col)
    for d in [-1, 1]:
        g(0, 0, 1, 0, d < 0)
        l("M74 225V14L94 36V218", detail, 2.75)
        l("M99 181V22L89 8H74M68 185V34", light(col, 0.32), 1.5)
        jewel(84, 74, 10, detail)
        jewel(84, 100, 4, detail)
        c(84, 112, 2, detail)
        rect(70, 177, 49, 135, detail, 8)
        rect(80, 189, 29, 123, col, 7)
        rect(85, 199, 3, 111, light(col, 0.41), 1)
        p("M75 18L92 37V53L75 38Z M75 126L92 139V173L87 155Z", light(col, 0.17))
        l("M73 184H115M75 188V270M93 195H102L105 201V238", light(detail, 0.48), 1.2)
        jewel(94, 216, 5.2, detail)
        end()
    end()


def svg(body, back=False):
    box = "M14 78Q14 15 77 15H283Q346 15 346 78V428Q346 448 326 448H34Q14 448 14 428Z"
    if back:
        box = "M0 0H360V540H0Z"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="540" viewBox="0 0 360 540" stroke-linecap="round" stroke-linejoin="round"><defs><clipPath id="frame"><path d="'
        + box
        + '"/></clipPath></defs><rect width="360" height="540" fill="'
        + W
        + '"/><g clip-path="url(#frame)">'
        + "".join(body)
        + "</g></svg>"
    )


def paint(doc, k=3):
    return Image.open(
        io.BytesIO(cairosvg.svg2png(bytestring=doc.encode(), output_width=360 * k, output_height=540 * k))
    ).convert("RGB")


def blend(f, s, q):
    return "#" + "".join(f"{round(int(f[i:i+2],16)*(1-q)+int(s[i:i+2],16)*q):02X}" for i in [1, 3, 5])


def shade(f, q=0.22):
    return blend(f, I, q)


def light(f, q=0.32):
    return blend(f, W, q)


def contour(d, f, w=1.5):
    l(d, light(f, 0.43) if f != W else "#DCAD67", w)


def raydisk(x, y, r, f, second):
    c(x, y, r, f)
    c(x, y, r * 0.896, "none", second, max(0.91, 0.011 * r))
    c(x, y, r * 0.937, "none", second, max(0.8, 0.01 * r))


def grip(x, y, z=1, a=0, skin=K, flip=False):
    g(x, y, z, a, flip)
    low = blend(skin, E, 0.55)
    p("M-11 2Q-14 -11 -4 -11L5 -10Q12 -9 10 -4L9 7Q8 13 1 11.6L-5 10Q-9 9 -11 2Z", low)
    # 四指绕过握柄，拇指斜覆在食指上方。小指单独收窄。
    for j in range(4):
        g(-7.7 + j * 0.47, -7 + j * 5, 1, 4 - j * 2.7)
        w = (17.85, 17.92, 16.91, 15.25)[j]
        p(f"M0 -1Q5 -2.4 {w-2.6} -2.19C{w+1.6} -2 {w+.5} 2 {w-2.25} 2.16Q5 2.35 0 2Z", skin)
        p(f"M{w-5.2} -1.32q4.55 -.63 3.88 1.11q-.25 1 -3.58 .77Z", light(skin, 0.42))
        l(f"M{6-j*.18} -1l-.5 1.56", blend(skin, E, 0.31), 0.83)
        end()
    p("M-9 4.7Q-15 -5.3 -7.5 -10Q-3 -12.2 4 -9Q8 -6 4 -5L-2 -6L-5 1Q-6 3.6 -9 4.7Z", skin)
    l("M-7 2Q-5 0 -2 -6L4 -5", low, 1.06)
    l("M-7 -8L-3 -9M1 -8L3 -7", light(skin, 0.52), 1)
    end()


def palm(x, y, z=1, a=0, skin=F, flip=False):
    """托起圆球、星币或杯座，定位点在器物底缘中央。"""
    g(x, y, z, a, flip)
    low = blend(skin, E, 0.51)
    p(
        "M-20 8Q-19 2 -14 -5Q-6 -15 -3.6 -10.3Q-3 -9 -7.2 -3.4Q1 -.2 6 -1.8L17 -6.5Q21 -7.2 20.6 -4.7Q25 -5 22 -1L18 2Q19 3 16 5.2Q8 11 1 11L-12 12Q-21 17 -20 8Z",
        skin,
    )
    p("M-17 11L-6 8Q9 8 21 -1Q18 5 2 11L-12 13Q-16 13 -17 11Z", low)
    l("M-13 1Q-11 -1 -7 -3M-5 2Q4 4 20 -4.2M-2 5Q6 6 18 1.5", low, 1.04)
    l("M-8 -7L-6 -9M13 -3L16 -4", light(skin, 0.43), 1.08)
    end()


def fingers(x, y, z=1, a=0, skin=F, flip=False):
    """舒展的手，从腕部沿局部横轴向右。"""
    g(x, y, z, a, flip)
    low = blend(skin, E, 0.57) if skin != I else N
    p(
        "M-3 -4Q1 -5 6 -10L12.5 -13.1C16.1 -14.5 17 -11.9 14.5 -10L9 -6L23.5 -7.3Q28 -7.4 25.8 -3.55L29 -3Q32.5 -.55 28 .71L26.3 1Q29 4 25.5 4.79L21 5Q24 7.7 19 8.3L9 8Q1 7 -3 4.5Z",
        skin,
    )
    l("M9 -6L6 -3M12 -2.2L25.4 -3.58M13 1.24L26 1M11 4.15L21 5", low, 1.03)
    if skin != I:
        p("M1 3.1Q7 7 20 7L19 8.3L8 7.9L1 5.8Z", blend(skin, E, 0.27))
        l("M20 -5.3L23.8 -5.65M24 -1.3L27.7 -1.33M22.4 2.7L24.8 2.67", light(skin, 0.43), 0.94)
    end()
