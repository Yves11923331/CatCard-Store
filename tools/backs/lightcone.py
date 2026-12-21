"""光锥。以初版 100 × 150 画幅为准，星心、光束、行星和轨道沿用原坐标。"""
from math import cos, radians, sin
from random import Random

from art import (dot, flare, four, gem, halo, line, linear, move, oval, pair,
                 path, polar, radial, ring, roundel, turn)

# 初版底色三阶、光色、镀层的阴影和反光。
PALETTES = {
    'lightcone':  ('#0b1422', '#0d1224', '#05060f', '#eef3ff', '#7cc8ff', '#caa8ff', '#ffdb92'),
    'lightcone3': ('#0a1a2c', '#0a1a2c', '#040a13', '#7cc8ff', '#4184df', '#7cc8ff', '#98fffa'),
    'lightcone4': ('#1a1030', '#160d28', '#07040e', '#caa8ff', '#9666f2', '#caa8ff', '#ffbce3'),
    'lightcone5': ('#2b1d08', '#201606', '#0b0702', '#ffdb92', '#ef8641', '#ffdb92', '#fffab6'),
}
WHITE = '#fffefa'
ICE = '#e9f2ff'
FOIL = 'foil'


def paints(key):
    top, mid, bottom, glow, blue, iris, honey = PALETTES[key]
    return '\n'.join((
        linear('bg', [(0, top), (.55, mid), (1, bottom)], 'x2=".35" y2="1"'),
        linear('acc', [(0, blue), (.5, iris), (1, honey)]),
        linear(FOIL, [(0, iris), (.12, WHITE), (.28, blue), (.43, iris), (.51, WHITE),
                      (.6, honey), (.78, iris), (.88, WHITE), (1, honey)]),
        linear('beam', [(0, glow, 0), (.35, glow, .55), (.55, WHITE, .7),
                        (.7, glow, .45), (1, glow, 0)], 'x2="0" y2="1"'),
        linear('light', [(0, glow, 0), (.25, glow, .22), (.5, WHITE, .95),
                         (.68, honey, .46), (1, glow, 0)], 'x2="0" y2="1"'),
        linear('shard', [(0, WHITE), (.38, glow), (.67, blue), (1, iris)], 'x2=".4" y2="1"'),
        linear('facet', [(0, iris), (.52, honey), (1, WHITE)], 'x2="0" y2="1"'),
        linear('ray', [(0, iris, .03), (.65, glow, .6), (1, WHITE, 0)], 'x2="0" y2="1"'),
        radial('glow', [(0, glow, .24), (.5, glow, .064), (1, glow, 0)]),
        radial('crystal', [(0, WHITE), (.45, glow), (.73, iris), (1, blue)]),
        halo('cool', blue), halo('warm', honey), halo('mist', iris), halo('shine', WHITE),
    ))


def sky(key):
    # 两个星群和光锥的相对位置与原图相同。细微星尘按亮度分组，避免几百个独立节点。
    top, _, _, glow, blue, iris, honey = PALETTES[key]
    out = [path('M0 0H100V150H0Z', 'bg'),
           oval(50, 66, 52, 78, 'glow'),
           oval(24, 39, 43, 61, 'cool', opacity=.21),
           oval(77, 95, 44, 48, 'warm', opacity=.18),
           oval(51, 65, 45, 37, 'mist', opacity=.19)]
    rng = Random(24016)
    for count, size, tint, alpha in ((310, .085, ICE, .5), (118, .13, iris, .62),
                                     (74, .17, WHITE, .76), (30, .22, honey, .8)):
        pts = [(rng.uniform(5, 95), rng.uniform(5, 145)) for _ in range(count)]
        dust = ' '.join(f'M{x:.2f} {y:.2f}h.01' for x, y in pts
                        if (x-50)**2 + (y-66)**2 > 13**2)
        out.append(line(dust, tint, round(2*size, 2), alpha))
    for x, y, r in [(27, 15, .27), (88, 33, .23), (12, 51, .25), (88, 61, .32),
                    (16, 91, .21), (80, 111, .3), (26, 118, .19), (67, 22, .16),
                    (34, 92, .15), (72, 129, .18), (11, 31, .14), (91, 16, .17)]:
        out.append(dot(x, y, r, ICE, .68))
    for x, y, r in [(19, 21, 2.64), (78, 23, 2.16), (87, 67, 1.14),
                    (13, 104, 1.12), (31, 126, .78), (84, 37, .82),
                    (65, 16, .76), (22, 111, 1.76), (33, 24, .58), (14, 63, .69),
                    (81, 132, .9), (34, 86, .82), (69, 51, .94), (63, 94, .64)]:
        out += [dot(x, y, round(r*3.4, 2), 'mist', .38),
                flare(x, y, r, round(r*1.14, 2), WHITE, .98)]
    for nodes in [[(15, 24), (23, 17), (32, 22), (28, 29), (19, 30)],
                  [(82, 108), (86, 116), (78, 126), (69, 124), (74, 113)]]:
        out.append(line('M' + ' '.join(f'{x} {y}' for x, y in nodes) + 'Z', 'acc', .15, .48))
        for i, (x, y) in enumerate(nodes):
            out += [dot(x, y, 1.55, 'warm', .43), dot(x, y, .36 if i%2 else .26, glow)]
            if i in (0, 3):
                out.append(oval(x, y, .74, .74, 'none', iris, .1, .9))
    out.append(line('M28 29L33 24L39 26M74 113L71 118L65.5 120M78 23L72 18L65 16',
                    iris, .11, .38))
    return '\n'.join(out)


def shaft():
    # 仍是上窄下宽的单束光。玻璃边、折射及两条极细的高光线都落在原光束边缘。
    return '\n'.join([
        path('M47 4L53 4 61 146 39 146Z', 'beam', opacity=.46),
        path('M47 4L50 4 50 146 39 146Z', 'light', opacity=.29),
        path('M53 4L51 4 53 146 61 146Z', 'light', opacity=.18),
        path('M49.7 5L50.3 5 50.7 145 49.3 145Z', 'light', opacity=.67),
        line('M47 4L39 146M53 4L61 146', 'light', .22, .76),
        line('M45.7 9L36.4 139M54.3 9L63.6 139', 'light', .095, .52),
        path('M50 10L50.07 56 50.2 126 49.8 126 49.93 56Z', 'light'),
        oval(50, 27, 10, 26, 'mist', opacity=.46),
        oval(50, 106, 19, 29, 'warm', opacity=.32),
    ])


def dial(key):
    _, _, _, glow, blue, iris, honey = PALETTES[key]
    out = [ring(31, 'acc', .32, .8), ring(30.42, 'foil', .13, .57),
           ring(24.5, 'acc', .22, .76), ring(25.15, 'foil', .11, .34),
           ring(35.5, 'acc', .1, .56),
           '<circle r="35.5" fill="none" stroke="url(#acc)" stroke-width=".23" '
           'stroke-dasharray=".9 2.1" opacity=".58"/>']
    # 同一把刻度绕盘旋转。弧段和指针留出空档，保证缩到牌桌大小时仍有层次。
    ticks = []
    for i in range(-14, 15):
        a = i * 2.5
        end = 33.25 if i % 6 == 0 else 32.65 if i % 3 == 0 else 32.13
        x1, y1 = polar(31.52, a)
        x2, y2 = polar(end, a)
        ticks.append(f'M{x1} {y1}L{x2} {y2}')
    segment = [
        line(' '.join(ticks), glow, .165, .85),
        line('M-16.65 -21.7A27.35 27.35 0 0 1 16.65 -21.7', 'acc', .12, .65),
        path('M-16.9 -21.5Q-14.9 -24.2 -9 -25.82A27.37 27.37 0 0 0 -16.9 -21.5Z', 'foil'),
        path('M16.9 -21.5Q14.9 -24.2 9 -25.82A27.37 27.37 0 0 1 16.9 -21.5Z', 'foil'),
        path('M-1.42 -35.5L0 -38.45 1.42 -35.5 0 -32.55Z', '#12192c', 'foil', .18),
        gem(0, -35.5, .76, 1.72, 'facet'),
        dot(0, -35.5, .27, WHITE),
        line('M-1.9 -35.47L-5.3 -35.1M1.9 -35.47L5.3 -35.1', 'foil', .25),
        gem(0, -27.54, .52, .94, 'foil'),
        dot(0, -29.14, .21, WHITE),
        dot(-18.65, -20.02, .38, honey), dot(18.65, -20.02, .38, glow),
    ]
    out.append(roundel('scale', '\n'.join(segment), 4))
    station = [
        line('M-5.25 -30.55Q0 -32.8 5.25 -30.55', 'foil', .21, .94),
        line('M-5.65 -35.05Q0 -36.8 5.65 -35.05', 'foil', .29, .86),
        oval(0, -31, 1.28, 1.28, '#152039', 'foil', .21),
        dot(0, -31, .72, 'crystal'), dot(0, -35.5, .41, WHITE),
        gem(0, -33.45, .22, .59, iris),
    ]
    out.append(turn(roundel('jewels', '\n'.join(station), 4), 45))
    # 六十四条细射线随主星隐入内圈。
    rays = []
    for i in range(1, 17):
        angle = i * 4.5 + 6.75
        x, y = polar(22.7 if i%3 else 24.5, angle)
        a, b = polar(8, angle)
        rays.append(f'M{x} {y}L{a} {b}')
    out.append(roundel('rays', line(' '.join(rays), glow, .09, .54), 4))
    out.append(ring(17.25, 'acc', .13, .38))
    return '\n'.join(out)


def orbit(key):
    _, _, _, glow, blue, iris, honey = PALETTES[key]
    orbit_ring = [
        oval(0, 0, 39, 11, 'none', 'foil', .29, .94),
        oval(0, 0, 40.14, 11.6, 'none', 'acc', .115, .49),
        path('M-39 0C-38.4 -4.58 -28.49 -8.28 -15.68 -10.09'
             'C-31.71 -8.59 -39.65 -4.3 -39 0Z', 'foil'),
        path('M39 0C38.4 4.58 28.49 8.28 15.68 10.09'
             'C31.71 8.59 39.65 4.3 39 0Z', 'foil'),
    ]
    for angle, r in [(52, .35), (70, .19), (138, .62), (165, .32), (204, .36),
                     (222, .23), (287, .5), (316, .19), (336, .41)]:
        x = round(39*cos(radians(angle)), 2)
        y = round(11*sin(radians(angle)), 2)
        orbit_ring += [dot(x, y, round(r*4, 2), 'shine', .44), dot(x, y, r, WHITE)]
    # 原来的伴星与远端的微小星屑。
    planet = [
        dot(0, 0, 6, 'warm', .51), dot(0, 0, 1.27, 'foil'),
        path('M-1.11 .04A1.12 1.12 0 0 0 .99 .54Q-.64 1.15 -.48 -1Z', blue, opacity=.69),
        dot(-.37, -.55, .32, WHITE),
        turn(line('M-1.26 -.38C-5 .09 -1.75 .7 0 .53S5 -.44 1.19 -.46', glow, .13), -21)
    ]
    return '\n'.join([turn('\n'.join(orbit_ring), -24), move('\n'.join(planet), 32, -15),
                      dot(-32.8, 8.1, .61, 'crystal'), dot(-34.2, 8.3, .22, honey)])


def star(key):
    # 白色主星和嵌套的小星都保留初版外形。较暗的切面压在白边之内。
    _, _, _, glow, blue, iris, honey = PALETTES[key]
    base = 'M0 -25L4 -4.4 24.6 0 4 4.4 0 25 -4 4.4 -24.6 0 -4 -4.4Z'
    center = 'M0 -15L2.2 -2.2 15 0 2.2 2.2 0 15 -2.2 2.2 -15 0 -2.2 -2.2Z'
    edges = [
        path('M0 -24.6L3.93 -4.37 0 0Z', 'shard', opacity=.9),
        path('M0 -24.6L-2.27 -3.49 0 -15Z', 'facet', opacity=.78),
        path('M0 -24.6L.33 -15 0 -1.25Z', WHITE),
        path('M-4.1 -4.25L-2.2 -2.2 -3.06 -5.32Z', 'acc', opacity=.85),
    ]
    secondary = [
        path('M0 -19L.64 -8.63 2.16 -2.16 0 0 -2.16 -2.16 -.64 -8.63Z',
             'ray', opacity=.77),
        line('M0 -8V-19.8', glow, .17, .61),
        gem(0, -16.38, .44, 1.58, 'foil'),
        dot(0, -20.01, .33, WHITE), dot(0, -21.15, .16, WHITE)
    ]
    return '\n'.join([
        dot(0, 0, 27, 'mist', .49), dot(0, 0, 18, 'shine', .31),
        turn(roundel('spokes', '\n'.join(secondary), 4), 45),
        path('M0 -28L4.6 -4.6 28 0 4.6 4.6 0 28 -4.6 4.6 -28 0 -4.6 -4.6Z',
             'acc', 'foil', .09, .41),
        path(base, WHITE),
        roundel('cut', '\n'.join(edges), 4),
        path(base, 'none', WHITE, .21, .94),
        path(center, 'acc', WHITE, .1),
        roundel('cutInner', path('M0 -15L2.2 -2.2 0 0Z', 'shard', opacity=.96)
                + path('M0 -15L-2.2 -2.2 -.29 -.29Z', 'facet', opacity=.58), 4),
        path('M-4 -4L0 -2.65 4 -4 2.65 0 4 4 0 2.65 -4 4 -2.65 0Z', WHITE, opacity=.8),
        gem(0, 0, 4.72, 4.72, 'foil'),
        gem(0, 0, 3.93, 3.93, PALETTES[key][1]),
        gem(0, 0, 3.44, 3.44, 'acc'),
        dot(0, 0, 2.28, 'crystal'), dot(0, 0, 1.6, WHITE),
        flare(0, 0, 5.2, 5.2, WHITE, .98),
    ])


def pendants(key):
    _, _, _, glow, blue, iris, honey = PALETTES[key]
    top = [
        path('M46 3L50 9.75 54 3Z', '#0c1022', 'foil', .21),
        gem(50, 5.42, 1.28, 2.14, 'foil'),
        line('M50 10V14.1M50 20.5V26.2', glow, .14),
        dot(50, 17.12, 8, 'mist', .45), flare(50, 17.12, 2.16, 3.87, WHITE),
        dot(50, 11.85, .3, WHITE), dot(50, 23.9, .4, WHITE),
        line('M36 8Q46 9 50 19Q54 9 64 8', 'foil', .13, .72),
    ]
    bottom = [
        path('M30 107Q50 116 70 107Q50 117.1 30 107Z', 'foil', opacity=.88),
        line('M30 107Q50 116 70 107M35 113Q50 120 65 113', 'acc', .21, .9),
        line('M38 115Q50 120.3 62 115', 'foil', .1, .6),
        line('M50 105V117M50 121V126.7M50 135V146', glow, .13, .88),
        dot(50, 119.5, 1, 'crystal'), dot(50, 119.5, 4.85, 'warm', .61),
        oval(50, 119.5, 1.72, 1.72, 'none', 'foil', .16),
        gem(50, 124.3, .34, .78, WHITE), gem(50, 140.4, .58, 1.33, 'foil'),
        dot(50, 138.02, .25, honey), dot(50, 136.78, .16, honey),
        path('M46.48 147L50 143 53.52 147Z', 'foil'),
        path('M47.71 147L50 144.44 52.29 147Z', '#141426'),
    ]
    for x, y, s in [(30, 107, .58), (35, 113, .39), (39.2, 110.18, .24),
                    (44.45, 116.02, .23), (42.68, 119.5, .15)]:
        for xx in (x, round(100-x, 2)):
            bottom += [dot(xx, y, s, 'foil'), dot(xx, y, round(.5*s, 2), WHITE)]
    count = 3 if key == 'lightcone' else int(key[-1])
    for i in range(count):
        x = (i - (count-1)/2) * 5.1
        y = round(130.65 - .013*x*x, 2)
        size = (3.28 if i == 1 else 1.22) if key == 'lightcone' else 1.94
        bottom += [dot(50+x, y, 4.15, 'mist', .33), flare(50+x, y, size, size*1.25, 'foil'),
                   flare(50+x, y, size*.58, size*.88, WHITE)]
    return '\n'.join(top + bottom)


def frame():
    corner = [
        path('M0 0H19.7L13.77 .53H7.72Q1.5 1.5 .53 7.72V13.77L0 19.7Z', 'foil'),
        path('M1.18 1.18L4.72 1.83 6.01 6.01 1.83 4.72Z', 'acc'),
        path('M1.18 1.18L6.01 6.01 1.83 4.72Z', 'shard'),
        line('M1.2 24V10.6Q1.2 7.2 6.4 6.4Q7.2 1.2 10.6 1.2H24', 'foil', .14),
        line('M2.27 14.32L2.27 9.7L4.27 8.02L12.9 16.65M14.32 2.27L9.7 2.27L8.02 4.27L16.65 12.9',
             'acc', .105, .52),
        line('M6.96 6.96L10.71 10.71', 'foil', .21),
        flare(7.5, 7.5, 1.2, 1.2, WHITE),
        dot(11.25, 11.25, .25, WHITE),
        path('M1.2 25.2L2 27.1 1.2 32.8 .4 27.1Z', 'foil'),
        path('M25.2 1.2L27.1 2 32.8 1.2 27.1 .4Z', 'foil'),
        line('M1.2 34.6V52.75M34.6 1.2H41.8', 'foil', .115, .75),
        dot(1.2, 53.45, .26, 'foil'), dot(1.2, 54.45, .16, 'foil'),
    ]
    return '\n'.join([
        path('M3 3H97V147H3Z', 'none', 'foil', .24, .93),
        path('M2.35 2.35H97.65V147.65H2.35Z', 'none', 'acc', .09, .48),
        move(four('fillet', move('\n'.join(corner), -47, -72)), 50, 75),
        move(pair('side', move(gem(0, 0, .76, 3.6, 'foil')
                                + gem(0, 0, .31, 1.87, '#141729'), -47, 0)), 50, 75),
    ])


def draw(key):
    title = {'lightcone': '全部', 'lightcone3': '三星', 'lightcone4': '四星', 'lightcone5': '五星'}[key]
    core = '\n'.join([dial(key), orbit(key), star(key)])
    body = '\n'.join([sky(key), shaft(), move(core, 50, 66), frame(), pendants(key)])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
  width="1080" height="1620" viewBox="0 0 100 150">
<title>光锥 · {title}</title>
<defs>
{paints(key)}
</defs>
<g stroke-linecap="round" stroke-linejoin="round">
{body}
</g>
</svg>
"""
