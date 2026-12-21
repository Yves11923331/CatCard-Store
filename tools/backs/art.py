"""共用的 SVG 画笔。紫薇以牌心为原点，光锥沿用初版左上原点。"""
from math import cos, radians, sin


def color(name):
    if name.startswith(('#', 'url(')) or name == 'none':
        return name
    return f'url(#{name})'


def paint(fill, stroke, weight, opacity):
    s = f'fill="{color(fill)}"'
    if stroke != 'none':
        s += f' stroke="{color(stroke)}" stroke-width="{weight}"'
    if opacity != 1:
        s += f' opacity="{opacity}"'
    return s


def path(d, fill='none', stroke='none', weight=1, opacity=1):
    return f'<path d="{d}" {paint(fill, stroke, weight, opacity)}/>'


def line(d, stroke, weight=1, opacity=1):
    return path(d, 'none', stroke, weight, opacity)


def oval(x, y, rx, ry, fill='none', stroke='none', weight=1, opacity=1):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" '
            f'{paint(fill, stroke, weight, opacity)}/>')


def dot(x, y, r, fill, opacity=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" {paint(fill, "none", 0, opacity)}/>'


def ring(r, stroke, weight=1, opacity=1):
    return f'<circle r="{r}" {paint("none", stroke, weight, opacity)}/>'


def group(items, transform='', opacity=1):
    att = f' transform="{transform}"' if transform else ''
    if opacity != 1:
        att += f' opacity="{opacity}"'
    return f'<g{att}>\n{items}\n</g>'


def turn(items, angle):
    return group(items, f'rotate({angle:g})')


def move(items, x, y):
    return group(items, f'translate({x} {y})')


def repeat(name, items, transforms):
    parts = [f'<g id="{name}">\n{items}\n</g>']
    parts += [f'<use xlink:href="#{name}" transform="{t}"/>' for t in transforms]
    return '\n'.join(parts)


def pair(name, items):
    """按牌心转 180° 复用构图。"""
    return repeat(name, items, ['rotate(180)'])


def four(name, items):
    return repeat(name, items, ['scale(-1 1)', 'rotate(180)', 'scale(1 -1)'])


def roundel(name, items, count):
    return repeat(name, items, [f'rotate({360*i/count:.5f})' for i in range(1, count)])


def polar(r, degrees):
    a = radians(degrees)
    return (round(r*sin(a), 2), round(-r*cos(a), 2))


def flare(x, y, w, h, fill, opacity=1):
    return group(path('M0 -1 C.1 -.2 .14 -.12 1 0 C.14 .12 .1 .2 0 1 '
                      'C-.1 .2 -.14 .12 -1 0 C-.14 -.12 -.1 -.2 0 -1Z', fill),
                 f'translate({x} {y}) scale({w} {h})', opacity)


def gem(x, y, w, h, fill):
    return path(f'M{x} {y-h}l{w} {h} -{w} {h} -{w} -{h}Z', fill)


def stops(values):
    result = []
    for value in values:
        pos, col, *alpha = value
        opacity = f' stop-opacity="{alpha[0]}"' if alpha else ''
        result.append(f'  <stop offset="{pos}" stop-color="{col}"{opacity}/>')
    return '\n'.join(result)


def linear(name, values, axis='x1="0" y1="0" x2="1" y2="1"'):
    return f'<linearGradient id="{name}" {axis}>\n{stops(values)}\n</linearGradient>'


def radial(name, values):
    return f'<radialGradient id="{name}">\n{stops(values)}\n</radialGradient>'


def halo(name, tint):
    return radial(name, [(0, tint), (.22, tint, .63), (.55, tint, .16), (1, tint, 0)])


def svg(title, defs, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
  width="1080" height="1620" viewBox="-360 -540 720 1080">
<title>{title}</title>
<defs>
{defs}
</defs>
<g stroke-linecap="round" stroke-linejoin="round">
{body}
</g>
</svg>
"""
