#!/usr/bin/env python3
"""绘制光锥、紫薇星曜的矢量图稿、安装用牌背、共用牌面底图和商店封面。"""
import argparse
import io
from pathlib import Path

import cairosvg
import numpy as np
from PIL import Image, ImageChops, ImageColor, ImageFilter

import lightcone
import tree
import ziwei28

ROOT = Path(__file__).resolve().parents[2]
KEYS = [*lightcone.PALETTES, 'ziwei28']
SIZE = (1080, 1620)


def rgb(tint):
    return np.array(ImageColor.getrgb(tint), dtype=np.float32)


def mist(rng, shape, step):
    w, h = SIZE
    field = rng.standard_normal((h//step+2, w//step+2), dtype=np.float32)
    return np.asarray(Image.fromarray(field).resize(shape, Image.Resampling.BICUBIC))


def foil_lustre(im, key):
    """光晕和星际尘埃只在制版时叠加，SVG 线版无需依赖外部纹理。"""
    rng = np.random.default_rng(20261221)
    out = np.asarray(im, dtype=np.float32)
    w, h = SIZE
    y, x = np.ogrid[:h, :w]
    x = x.astype('f') * (100 / w) - 50
    y = y.astype('f') * (150 / h) - 66
    colors = lightcone.PALETTES[key]
    cold, warm = rgb(colors[4]), rgb(colors[6])
    tone1 = cold * np.array([.56, .65, .9], dtype='f')
    tone2 = warm * np.array([.9, .51, .55], dtype='f')
    clouds = np.zeros((h, w), dtype='f')
    for s, amp in [(122, .88), (60, .52), (30, .32), (14, .22), (7, .14), (3, .075)]:
        clouds += mist(rng, SIZE, s) * amp
    # 从左下到右上的半透明星河与斜轨道呼应。带内尘埃随距离衰减。
    v = y + .67*x + 5.7*clouds + 7*np.sin(.132*x) + 1
    ridge = np.exp(-(v/15)**2) + .32*np.exp(-(v/32)**2)
    density = np.maximum(0, .92 + clouds*.54) * ridge
    density += .42 * np.exp(-((y + .7*x - 50 - 4.5*clouds)/12)**2) * np.abs(clouds)
    density += .32 * np.exp(-((y + .57*x + 50 + 4.2*clouds)/12)**2) * np.abs(clouds)
    density *= (.32 + .68*(1 - np.exp(-(x*x+y*y)/320))) * np.clip((48-abs(x))*.14, 0, 1)
    flecks = rng.random((h, w), dtype='f')
    density *= .108 + np.maximum(0, flecks-.995)*52
    density *= np.clip(1-out.mean(axis=2)/188, 0, 1)
    ratio = (.5 + .43*np.sin(.088*x + .051*y + clouds*.9))
    out += (density*ratio)[:, :, None]*tone1 + (density*(1-ratio))[:, :, None]*tone2
    # 暗背景上的宝石高光，避免白色主星溢色。
    hotspots = im.point([max(0, (v-144)*2.25) for v in range(256)]*3)
    glare = np.asarray(hotspots.filter(ImageFilter.GaussianBlur(6)), dtype='f') * .25
    glare += np.asarray(hotspots.filter(ImageFilter.GaussianBlur(27)), dtype='f') * .29
    out += (1-out/255) * glare
    return Image.fromarray(np.clip(out+.5, 0, 255).astype('uint8'))


def raster(art):
    raw = cairosvg.svg2png(bytestring=art.encode(), output_width=SIZE[0]*2, output_height=SIZE[1]*2)
    with Image.open(io.BytesIO(raw)) as plate:
        return plate.convert('RGB').resize(SIZE, Image.Resampling.LANCZOS)


def render(key):
    art = ziwei28.draw() if key == 'ziwei28' else lightcone.draw(key)
    result = raster(art)
    if key == 'ziwei28':
        # 消除栅格化的亚像素偏差，让上下两半旋转重合。
        result = ImageChops.blend(result, result.transpose(Image.Transpose.ROTATE_180), .5)
    else:
        result = foil_lustre(result, key)
    return art, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest', type=Path, default=ROOT)
    parser.add_argument('decks', nargs='*')
    args = parser.parse_args()
    for key in args.decks or KEYS:
        if key not in KEYS:
            parser.error('未知牌组 ' + key)
        art, result = render(key)
        deck = args.dest / 'decks' / key
        (deck / 'faces').mkdir(exist_ok=True, parents=True)
        (args.dest / 'covers').mkdir(exist_ok=True, parents=True)
        (deck / 'back.svg').write_text(art, encoding='utf-8')
        result.save(deck / 'faces/_back.png', optimize=True)
        cover = result.resize((480, 720), Image.Resampling.LANCZOS)
        cover.save(args.dest / 'covers' / (key+'.jpg'), quality=95, subsampling=0, optimize=True)
        if key == 'ziwei28':
            face = tree.draw()
            (deck / 'face.svg').write_text(face, encoding='utf-8')
            raster(face).save(deck / 'faces/magnolia.webp', quality=95, method=5)
        print(key, result.size, flush=True)


if __name__ == '__main__':
    main()
