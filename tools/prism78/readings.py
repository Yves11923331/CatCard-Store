"""棱光塔罗的牌义校对与手机排版。猫卡只保留纯文本和换行。"""

from render import ROOT, names


def rows(filename, width):
    data = [s.split("|") for s in (ROOT / filename).read_text(encoding="utf-8").splitlines() if s]
    assert len(data) == 78, (filename, len(data))
    for i, row in enumerate(data):
        assert len(row) == width and row[0] == names(i)[0], (filename, i, row)
        for text in row:
            assert text and text == text.strip() and not set(text).intersection("？?\t<>"), (
                filename,
                i,
                text,
            )
    return data


def read_all():
    basics = rows("牌义.txt", 7)
    contexts = rows("实战解牌.txt", 5)
    examples = rows("双牌案例.txt", 6)
    index = {names(i)[0]: i for i in range(78)}
    assert len(index) == 78
    results = []
    for i, (basic, context, example) in enumerate(zip(basics, contexts, examples)):
        cn, kw, lead, up_title, up, rev_title, rev = basic
        _, love, love_rev, work, work_rev = context
        _, scene, other, side, case, variant = example
        assert other in index and other != cn and side in ("正", "逆"), example
        for line in (lead, up, rev, love, love_rev, work, work_rev, case, variant):
            assert line.endswith("。"), (cn, line)
        en = names(i)[1].title().replace(" Of ", " of ")
        mode = "大阿卡纳" if i < 22 else "小阿卡纳"
        pair, switched = [f"{cn}{face}位 ＋ {other}{side}位" for face in "正逆"]
        sections = [
            f"【正位】{up_title}\n{up}",
            f"【逆位】{rev_title}\n{rev}",
            f"【感情】\n正位｜{love}\n逆位｜{love_rev}",
            f"【工作】\n正位｜{work}\n逆位｜{work_rev}",
            f"【双牌实战】{scene}\n◇ {pair}\n{case}",
            f"◇ {switched}\n{variant}",
            f"{mode} · {en}",
        ]
        for heading in (up_title, rev_title, scene, pair, switched):
            assert len(heading) <= 16, (cn, heading)
        results.append(
            dict(
                name=cn,
                en=en,
                kw=kw,
                lead=lead,
                meaning="\n\n".join(sections),
                up_title=up_title,
                up=up,
                rev_title=rev_title,
                down=rev,
                love=love,
                love_rev=love_rev,
                work=work,
                work_rev=work_rev,
                scene=scene,
                other=index[other],
                pair=pair,
                switched=switched,
                case=case,
                variant=variant,
            )
        )
    for key in (
        "name",
        "kw",
        "lead",
        "up",
        "down",
        "love",
        "love_rev",
        "work",
        "work_rev",
        "scene",
        "pair",
        "case",
        "variant",
    ):
        assert len({r[key] for r in results}) == 78, key
    return results


if __name__ == "__main__":
    data = read_all()
    lengths = [len(r["meaning"]) for r in data]
    print(
        len(data),
        "张，详情长度",
        min(lengths),
        "到",
        max(lengths),
        "字，含索引共",
        sum(lengths) + sum(len(r["lead"]) for r in data),
        "字符",
    )
