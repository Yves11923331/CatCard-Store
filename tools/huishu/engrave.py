"""洄书木版绘图。所有坐标都以 1080 × 1620 为基准，中心图为 800 见方。"""
from pathlib import Path
import math, io, random, csv, os, sys
import cairosvg
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

SRC = Path(__file__).resolve().parent
BASE = SRC.parents[1]
DECK = BASE / 'decks' / 'huishu'
FACE = DECK / 'faces'
FONTS = [
    os.environ.get('HUISHU_FONT', ''),
    '/system/fonts/NotoSerifCJK-Regular.ttc',
    '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',
    '/usr/share/fonts/opentype/noto/NotoSerifCJKsc-Regular.otf',
]
FONT = next((f for f in FONTS if f and Path(f).is_file()),None)
if not FONT:
    raise SystemExit('请用 HUISHU_FONT 指向 Noto Serif CJK SC 字体。')
FIDX = int(os.environ.get('HUISHU_INDEX', '2' if FONT.endswith('.ttc') else '0'))
N = '#132e3b'       # key plate
I = '#f9edd3'       # raised paper
W = '#fff6db'
K = '#0e2837'
G = '#d7a552'
Y = '#f5cb79'
D = '#8e6438'
R = '#c23e28'
C = '#ea6540'
T = '#126462'
B = '#428e8b'
E = '#89b6a4'
M = '#d8d5b3'
Z = 'none'
SIN = math.sin
COS = math.cos
PI = math.pi

def load_words():
    from build import words
    return words()

def elem(tag,**attrs):
    return '<'+tag+' '+' '.join(key.replace('_','-')+'="'+str(value)+'"' for key,value in attrs.items() if value is not None)+'/>'

def p(d,f=I,s=N,w=8,**kw):
    return elem('path',d=d,fill=f,stroke=s,stroke_width=w,**kw)

def l(d,s=N,w=7,**kw):
    return p(d,Z,s,w,**kw)

def c(x,y,r,f=I,s=N,w=7,**kw):
    return elem('circle',cx=x,cy=y,r=r,fill=f,stroke=s,stroke_width=w,**kw)

def e(x,y,rx,ry,f=I,s=N,w=7,**kw):
    return elem('ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=f,stroke=s,stroke_width=w,**kw)

def rect(x,y,width,height,f=I,s=N,w=7,rad=0,**kw):
    return elem('rect',x=x,y=y,width=width,height=height,fill=f,stroke=s,stroke_width=w,rx=rad,**kw)

def g(content,tr='',att=''):
    return '<g transform="'+tr+'" '+att+'>'+content+'</g>'

def at(x,y,content,k=1,angle=0):
    return g(content,f'translate({x} {y}) rotate({angle}) scale({k})')

def rot(content,angle,x=400,y=400):
    return g(content,f'rotate({angle} {x} {y})')

def mirror(content,x=400):
    return g(content,f'translate({2*x} 0) scale(-1 1)')

def both(content,x=400):
    return content+mirror(content,x)

def repeat(n,func):
    return ''.join(func(i) for i in range(n))

def star(x,y,r,col=Y):
    return at(x,y,p('M0 -50 Q6 -5 39 0 Q5 5 0 50 Q-6 5 -39 0 Q-6 -5 0 -50Z',col,Z,0),r/50)

def rays(x,y,r1,r2,count,ink,w=3,arc=360):
    return repeat(count,lambda j:rot(l(f'M{x} {y-r1} L{x} {y-r2}',ink,w),j*arc/count,x,y))

def hatch(d,pattern='fine',thick=None):
    return p(d, 'url(#'+pattern+')', Z,0)

def defs():
    patterns=''
    for name,color,angle,step,w in [('fine',N,32,12,3),('cross',N,-40,15,3),('ivory',I,45,11,3),('gold',G,35,13,3),('dark',N,32,10,5),('beam',N,0,9,3),('shade',N,90,10,3)]:
        patterns+=f'<pattern id="{name}" width="{step}" height="{step}" patternUnits="userSpaceOnUse" patternTransform="rotate({angle})"><rect width="{w}" height="{step}" fill="{color}"/></pattern>'
    return '<defs>'+patterns+'<clipPath id="med"><circle cx="400" cy="400" r="375"/></clipPath></defs>'

def flower(x,y,k=1,co=G,number=7):
    return at(x,y,repeat(number,lambda j:rot(p('M0 -4 Q-23 -29 0 -52 Q23 -29 0 -4Z',co,N,4),j*360/number,0,0))+c(0,0,10,I,N,4),k)

def leaf(x,y,angle=0,k=1,f=E):
    return at(x,y,p('M0 0 Q-53 -47 0 -110 Q51 -46 0 0Z',f,N,6)+l('M0 0 L0 -87 M0 -22 L-18 -51 M0 -38 L16 -64 M0 -53 L-12 -70',N,4),k,angle)

def drops(x,y,scale=1,col=I):
    return at(x,y,p('M0 -60 C-7 -32 -27 -17 -27 4 A27 27 0 0 0 27 4 C27 -17 8 -33 0 -60Z',col,N,5)+l('M-16 -2 Q-18 10 -7 17',N,4),scale)

def sky(num,kind='night',sun=None,horizon=None):
    # Landscape plates are clipped by the key circle. The negative space stays legible at 100 px.
    rng=random.Random(num*11+23)
    co={'night':N,'red':R,'sea':T,'haze':M,'sun':G,'dusk':'#743731'}[kind]
    dark=kind not in ('sun','haze')
    soft=I if dark else N
    a=rect(0,0,800,800,co,Z,0)
    if dark:
        for i in range(77):
            x,y=rng.randint(27,770),rng.randint(33,675)
            if ((x-400)**2+(y-400)**2)<343**2:
                if i%7==0:a+=star(x,y,rng.randint(10,18),soft)
                else:a+=c(x,y,rng.choice([2,2,2.6,3.8]),soft,Z,0)
    else:
        for i in range(20):
            y=rng.randint(60,650); x=rng.randint(0,740)
            a+=l(f'M{x} {y}h{rng.randint(25,150)}',soft,2,opacity='.35')
    if sun:
        x,y,r,color=sun[:4]
        if len(sun)>4:
            a+=rays(x,y,r+14,r+sun[4],52,soft,2.4)
        a+=c(x,y,r,color,Z,0)
        a+=c(x,y,r+8,Z,color,2)
    if horizon:
        y=horizon
        a+=p(f'M0 {y} H800 V800 H0Z',T if kind!='sea' else N,N,5)
        for i in range(34):
            x=rng.randint(-130,690);yp=y+rng.randint(0,max(1,768-y))
            a+=l(f'M{x} {yp}h{rng.randint(43,190)}',E if i%2 else N,rng.randint(2,5))
    return a

def waves(y=600,amp=28,lines=8,col=E):
    out=''
    for row in range(lines):
        start=-180+row*14%180; yy=y+row*25
        d=f'M{start} {yy}'+''.join(f'q50 -{amp} 100 0t100 0' for _ in range(6))
        out+=p(d+'V850H-250Z',N if row%3==0 else T,N,4)
        out+=l(d,col,4)
    return out

def mist(x,y,k=1,col=I):
    return at(x,y,p('M0 0 H201 A16 16 0 0 0 201 -32 H107 A13 13 0 1 1 107 -58 H158 A10 10 0 0 0 158 -78 H39 A11 11 0 0 0 39 -56 H55 A12 12 0 0 1 55 -32 H0 A16 16 0 0 0 0 0Z',col,N,4)+l('M29 -13H171M124 -45H248',N,3),k)

def hills(y=550,col=B):
    return p(f'M0 800V{y}l125 -80 62 32 215 -138 64 66 40 -25 98 99 72 -57 140 107V800Z',col,N,6)+hatch(f'M187 {y-48}l215 -138 64 66 40 -25 -74 127 182 148H92Z','fine')

def ring(num,inner):
    a=c(400,400,390,N,Z,0)+c(400,400,383,I,Z,0)+c(400,400,379,Z,G,5)
    a+=g(inner,'','clip-path="url(#med)"')
    a+=c(400,400,375,Z,N,6)
    return at(540,810,g(a,'translate(-400 -400)'),.975)

def channel(bitL,bitR,upper):
    ink=R if upper else T
    mid=336 if upper else 1284
    y0=mid+(80 if bitL=='事' else -80)
    y1=mid+(80 if bitR=='事' else -80)
    peak=316 if upper else 1304
    wave=f'M0 {y0} H120 C280 {y0} 295 {peak} 472 {peak} H608 C785 {peak} 800 {y1} 960 {y1} H1080'
    res=l(wave,ink,34)
    if not upper:res+=l(wave,I,7)
    for off in (-29,29):
        res+=at(0,off,l(wave,ink,3.5))
    # Cut direction into the centre of each flowing rule.
    mark=p('M-58 -16 H-19 L-27 -43 L58 0 L-27 43 L-19 16 H-58Z',ink,Z,0)+p('M-20 -17L24 0L-20 17L-8 0Z',I,Z,0)
    res+=at(540,peak,mark,1,0 if upper else 180)
    for x,y,bit,direction in [(0,y0,bitL,1),(1080,y1,bitR,-1)]:
        if bit=='言':
            icon=c(0,0,61,ink,Z,0)+c(0,0,40,Z,I,6)+c(0,0,18,I,Z,0)
        else:
            icon=p('M0 -66 66 0 0 66 -66 0Z',ink,Z,0)+p('M0 -42 42 0 0 42 -42 0Z',Z,I,6)+p('M0 -15 15 0 0 15 -15 0Z',I,Z,0)
        res+=at(x,y,icon)
        tick=l('M0 0H30',ink,4)+p('M34 0L44 -8L54 0L44 8Z',ink,Z,0)
        res+=at(x,mid*2-y,tick,1,0 if direction==1 else 180)
    return res

def frame():
    # The upper and lower inscriptions are written for two readers facing one another.
    corner=l('M58 157V82Q58 60 80 60H174',D,4)+l('M76 155V96Q76 78 94 78H173',G,3)
    side=star(84,516,28,G)+star(84,1104,28,G)+l('M35 540 V1080 M134 545V1075',G,3)
    frame=both(side,540)
    for k,color in enumerate((R,T)):
        title=both(corner+l('M263 133H343',D,4)+star(364,133,18,color),540)
        title+=rect(880,91,77,80,color,Z,0,10)+rect(886,97,65,68,Z,I,2,6)
        frame+=rot(title,180*k,540,810)
    return frame

def raster(content, width=1080):
    head='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1620" viewBox="0 0 1080 1620" stroke-linecap="round" stroke-linejoin="round">'
    doc=head+defs()+content+'</svg>'
    raw=cairosvg.svg2png(bytestring=doc.encode(),output_width=width,output_height=width*3//2)
    return Image.open(io.BytesIO(raw)).convert('RGB')

@lru_cache(maxsize=32)
def fnt(size):
    return ImageFont.truetype(FONT,size,index=FIDX)

def typecenter(draw,x,y,value,size,color,stroke=0,spacing=0):
    font=fnt(size)
    if spacing:
        for i,ch in enumerate(value):
            typecenter(draw,x+(i-(len(value)-1)/2)*(size+spacing),y,ch,size,color,stroke)
        return
    a,b,w,h=draw.textbbox((0,0),value,font=font,stroke_width=stroke)
    draw.text((x-(w+a)/2,y-(h+b)/2),value,font=font,fill=color,stroke_width=stroke,stroke_fill=color)

def rough(im,seed):
    # A light, repeatable grain. Printed areas take less of the fleck than the paper.
    rng=np.random.default_rng(seed)
    w,h=im.size
    field=np.zeros((h,w),np.float32)
    for k,strength in [(2,2.05),(6,2.0),(24,1.3),(80,1.05)]:
        rnd=rng.standard_normal((h//k,w//k),dtype=np.float32)
        field+=np.asarray(Image.fromarray(rnd).resize((w,h),Image.Resampling.BICUBIC))*strength
    field+=rng.standard_normal((h,w),dtype=np.float32)*2.1
    arr=np.array(im,dtype=np.float32)
    arr+=field[:,:,None]
    return Image.fromarray(arr.clip(0,255).astype('uint8'))

def write_card(word,scene,quick=False):
    a=rect(0,0,1080,1620,I,Z,0)+frame()
    num=int(word['id'])
    b=word['code']
    a+=channel(b[0],b[2],True)+channel(b[1],b[3],False)
    a+=ring(num,scene)
    im=raster(a)
    for name,verse,seal,ink in [(word['name'],word['verse'],'朱',R),(word['other'],word['echo'],'青',T)]:
        draw=ImageDraw.Draw(im)
        typecenter(draw,540,132,name,119,N,2,28)
        typecenter(draw,161,132,word['id'],49,D,1)
        typecenter(draw,919,131,seal,49,I,1)
        for i,ch in enumerate(verse):
            typecenter(draw,84,810+(i-3)*78,ch,62,ink,1)
        im=im.transpose(Image.Transpose.ROTATE_180)
    path=FACE/(word['id']+'.webp')
    if not quick:im=rough(im,1200+num)
    im.save(path,quality=87,method=5)

def example_spread():
    """Show the same row from both seats without gaps between the ports."""
    w, h = 360, 540
    example = Image.new('RGB', (3*w, 2*h+20), N)
    for ix, num in enumerate(('28','19','13')):
        with Image.open(FACE/(num+'.webp')) as src:
            im = src.resize((w,h), Image.Resampling.LANCZOS)
        example.paste(im, (ix*w,0))
        example.paste(im.transpose(Image.Transpose.ROTATE_180), ((2-ix)*w,h+20))
    example.save(DECK/'对席.webp',quality=92,method=5)

def sheet(path,words,cols=6,card_w=260):
    w=card_w;h=w*3//2
    r=math.ceil(len(words)/cols)
    im=Image.new('RGB',(cols*(w+18)+18,r*(h+18)+18),N)
    for ix,q in enumerate(words):
        t=Image.open(FACE/(q['id']+'.webp')).resize((w,h),Image.Resampling.LANCZOS)
        im.paste(t,(18+ix%cols*(w+18),18+ix//cols*(h+18)))
    im.save(path,quality=94)
