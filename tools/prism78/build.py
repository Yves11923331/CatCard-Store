"""在指定目录生成棱光塔罗的源数据、插画和商店封面。"""

import argparse, json, shutil
from readings import read_all
from guide import guide
from concurrent.futures import ProcessPoolExecutor
from render import ROOT, back, cover, make, Image, W

ID = "prism78"
TITLE = "棱光塔罗"


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def plot(args):
    i, d = args
    im = back() if i < 0 else make(i)
    dest = d / ("_back.webp" if i < 0 else f"{i:02}.webp")
    im.save(dest, format="WEBP", lossless=True, method=4)
    with Image.open(dest) as read:
        assert read.size == ((1080, 1620) if i < 0 else (1440, 2160))
        assert read.convert("RGB").tobytes() == im.tobytes()


def build(out, jobs, reuse=False):
    d = out / "decks" / ID
    faces = d / "faces"
    covers = out / "covers"
    for p in (faces, covers):
        p.mkdir(exist_ok=True, parents=True)
    words = read_all()
    style = dict(
        nameOn=False, kwOn=False, faceBg=W, faceTex=None, imgScale=100, imgX=0, imgY=0, imgFilter="none"
    )
    cards = []
    for i, row in enumerate(words):
        cards.append(
            dict(
                name=row["name"],
                keyword=row["kw"],
                meaning=row["meaning"],
                faceText=row["lead"],
                symbol=None,
                sym=None,
                color=4 if i < 22 else [0, 2, 3, 1][(i - 22) // 14],
                image=f"assets/deckimg/{ID}/{i:02}.webp",
                **style,
            )
        )
    manifest = dict(
        format=1,
        key=ID,
        name=TITLE,
        oldNames=[],
        order=80,
        onTable=True,
        addIfMissing=True,
        seed=True,
        symbols="none",
        useRev=True,
        back={"template": ID, "color": "#16213f"},
        backEdge=False,
        faceEdge=False,
        cardStyle=style,
        cards=cards,
    )
    meta = dict(
        id=ID,
        version="1.6.0",
        author="猫卡",
        tags=["塔罗", "原创", "韦特体系", "正逆位"],
        summary="愚者迈向悬崖，隐者提灯照路，星星把水倾入池塘和泥土。78 张彩色几何插画，按猫卡的 2∶3 牌面重新构图。中英文牌名和编号印在画面上，感情和工作各有正逆位解读。78 个双牌实战案例，每例只改变第一张牌的方向，方便对照。",
        cover=f"covers/{ID}.jpg",
        license="供猫卡用户个人非商业使用。详见随包 RIGHTS.md。",
        attribution="猫卡原创几何插画与中文牌义，采用传统塔罗意象，由生成式 AI 辅助设计和编写绘图程序。字形采用 Noto Serif CJK SC。",
        minAppVersion="3.0.5",
        order=80,
        updatedAt="2026-12-31",
    )
    write_json(d / "deck.json", manifest)
    write_json(d / "meta.json", meta)
    (d / "README.md").write_text(guide(), encoding="utf-8")
    shutil.copyfile(ROOT / "RIGHTS.md", d / "RIGHTS.md")
    cover().resize((480, 720), Image.Resampling.LANCZOS).save(
        covers / (ID + ".jpg"), quality=96, subsampling=0
    )
    if reuse:
        assert all((faces / ("_back.webp" if i < 0 else f"{i:02}.webp")).is_file() for i in range(-1, 78))
        return
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(plot, [(i, faces) for i in range(-1, 78)]))
    print("已生成 78 张牌面、对称牌背和商店封面", out)


if __name__ == "__main__":
    from pathlib import Path

    p = argparse.ArgumentParser(description=__doc__)
    default = ROOT.parents[1] if ROOT.parent.name == "tools" else ROOT.parent / "商店素材"
    p.add_argument("output", type=Path, nargs="?", default=default)
    p.add_argument("--jobs", type=int, default=3)
    p.add_argument("--text-only", action="store_true", help="已有全部插画时，仅重建文字、元数据和封面")
    args = p.parse_args()
    build(args.output, args.jobs, args.text_only)
