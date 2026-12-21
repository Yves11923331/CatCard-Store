"""从与猫卡相同的文本生成 GitHub 查阅版，不放进牌组安装包。"""

from readings import read_all
from render import names

GROUPS = ((0, 22, "大阿卡纳"), (22, 36, "权杖"), (36, 50, "圣杯"), (50, 64, "宝剑"), (64, 78, "星币"))


def guide():
    rows = read_all()
    lines = [
        "# 棱光塔罗 · 78 张牌义",
        "",
        "[返回商店](../../README.md)　·　[创作与使用说明](RIGHTS.md)　·　[绘制源文件](../../tools/prism78/)",
        "",
        "每张牌从画面中的一个细节开始。正位和逆位分别说明主要含义，感情与工作两节用同一情境对照两种方向。双牌实战固定第二张牌，只改变第一张牌的方向。",
        "",
        "例如[宝剑十](#宝剑十)配愚者正位，前一张说明旧方案的处境，后一张指出新的尝试。宝剑十正位时，重点是换个思路。转成逆位后，原来的成果也可能有一部分值得保留。",
        "",
        "## 牌名索引",
        "",
    ]
    for start, stop, group in GROUPS:
        lines.extend([f"**{group}**", ""])
        for lo in range(start, stop, 8 if start == 0 else 7):
            lines.extend(
                [
                    " · ".join(
                        f'[{r["name"]}](#{r["name"]})'
                        for r in rows[lo : min(stop, lo + (8 if start == 0 else 7))]
                    ),
                    "",
                ]
            )
    for start, stop, group in GROUPS:
        lines.extend(["## " + group, ""])
        for i in range(start, stop):
            r = rows[i]
            name = r["name"]
            lines.extend(
                [
                    f"### {name}",
                    "",
                    f'<img src="faces/{i:02}.webp" width="116" align="right" alt="{name}牌面">',
                    "",
                    f'{names(i)[2]}　·　{r["en"]}　·　{r["kw"]}',
                    "",
                    f'**{r["lead"]}**',
                    "",
                    f'**正位｜{r["up_title"]}**　{r["up"]}',
                    "",
                    f'**逆位｜{r["rev_title"]}**　{r["down"]}',
                    "",
                    '<br clear="right">',
                    "",
                    "| 情境 | 正位 | 逆位 |",
                    "|:--|:--|:--|",
                    f'| 感情 | {r["love"]} | {r["love_rev"]} |',
                    f'| 工作 | {r["work"]} | {r["work_rev"]} |',
                    "",
                    f'**双牌实战 · {r["scene"]}**',
                    "",
                    f'- **{r["pair"]}**　{r["case"]}',
                    f'- **{r["switched"]}**　{r["variant"]}',
                    "",
                    f'[对照另一张牌 · {rows[r["other"]]["name"]}](#{rows[r["other"]]["name"]})　·　[回到索引](#牌名索引)',
                    "",
                ]
            )
    return "\n".join(lines)
