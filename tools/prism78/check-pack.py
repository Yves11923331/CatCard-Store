"""核对实际分发的牌组、78 张原图、对称牌背、排版和实战牌例。"""

import base64
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import sys
import zipfile

from PIL import Image, ImageChops
from guide import guide
from readings import read_all
from render import ROOT, MAJ, MIN, document

STORE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parents[1]
DECK = STORE / "decks" / "prism78"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def decode(raw, kind, size):
    with Image.open(BytesIO(raw)) as im:
        assert im.format == kind and im.size == size and getattr(im, "n_frames", 1) == 1
        return im.convert("RGB")


def check():
    assert set(MAJ) == set(range(22)) and set(MIN) == set(range(22, 78))
    expected = read_all()
    src, meta = load(DECK / "deck.json"), load(DECK / "meta.json")
    [entry] = [d for d in load(STORE / "catalog.json")["decks"] if d["id"] == "prism78"]
    assert entry["id"] == src["key"] == meta["id"]
    assert entry["cardCount"] == len(src["cards"]) == len(expected) == 78
    assert entry["version"] == meta["version"] and entry["name"] == src["name"] == "棱光塔罗"
    decode((STORE / entry["cover"]).read_bytes(), "JPEG", (480, 720))
    decode(base64.b64decode(entry["thumbWebp"], validate=True), "WEBP", (144, 216))
    md = (DECK / "README.md").read_text(encoding="utf-8")
    assert md == guide()
    targets = set(re.findall(r"^#+ (.+)$", md, re.M))
    assert set(re.findall(r"\]\(#([^)]+)\)", md)) <= targets
    assert all((DECK / f).is_file() for f in re.findall(r'<img src="([^"]+)"', md))
    path = STORE / entry["pack"]
    assert path.stat().st_size == entry["size"] <= 40 * 1024 * 1024
    assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        assert z.read("RIGHTS.md") == (DECK / "RIGHTS.md").read_bytes() == (ROOT / "RIGHTS.md").read_bytes()
        assert "棱光塔罗（prism78）" in z.read("NOTICE").decode("utf-8")
        manifest = json.loads(z.read("manifest.json"))
        assert (manifest["app"], manifest["kind"], manifest["ver"]) == ("moka", "moka-deck-v1", 2)
        deck = manifest["deck"]
        assert deck["useRev"] and not deck["backEdge"] and not deck["faceEdge"]
        assert deck["name"] == src["name"] and len(deck["cards"]) == 78
        files = [deck["backImagePath"]] + [card["imagePath"] for card in deck["cards"]]
        assert len(set(files)) == 79 and manifest["images"] == dict.fromkeys(files, "image/webp")
        assert sorted(z.namelist()) == sorted(files + ["manifest.json", "NOTICE", "RIGHTS.md"])
        hashes = set()
        for i, member in enumerate(files, -1):
            filename = "_back.webp" if i < 0 else f"{i:02}.webp"
            raw = z.read(member)
            assert raw == (DECK / "faces" / filename).read_bytes(), filename
            assert raw[12:16] == b"VP8L", f"{filename} 需要使用无损 WebP"
            im = decode(raw, "WEBP", (1080, 1620) if i < 0 else (1440, 2160))
            hashes.add(hashlib.sha256(im.tobytes()).digest())
            if i < 0:
                assert not ImageChops.difference(im, im.transpose(Image.Transpose.ROTATE_180)).getbbox()
                continue
            document(i)  # 生成矢量文档时会按牌号核对花色及件数
            card, record = deck["cards"][i], expected[i]
            original = src["cards"][i].copy()
            assert original.pop("image") == "assets/deckimg/prism78/" + filename
            assert dict(original, imagePath=member) == card
            assert not card["nameOn"] and not card["kwOn"]
            assert [card[k] for k in ("name", "keyword", "faceText", "meaning")] == [
                record[k] for k in ("name", "kw", "lead", "meaning")
            ]
            meaning = card["meaning"]
            assert re.findall("【([^】]+)】", meaning) == ["正位", "逆位", "感情", "工作", "双牌实战"]
            assert meaning.count("正位｜") == meaning.count("逆位｜") == meaning.count("◇ ") == 2
            assert not re.search(r"[?？]|追问|反思题", meaning + card["faceText"])
            assert record["name"] in record["case"] and expected[record["other"]]["name"] in record["case"]
        assert len(hashes) == 79
    print("✓ 78 张牌面、对称牌背、封面、牌序、牌义、156 组牌例与查阅版通过校验。")
    print(path.name, entry["size"], entry["sha256"])


if __name__ == "__main__":
    check()
