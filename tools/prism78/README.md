# 棱光塔罗 · 绘制与维护

[查阅 78 张牌义](../../decks/prism78/README.md) · [创作与使用说明](RIGHTS.md) · [商店维护指南](../../维护指南.md)

牌面按猫卡的 2∶3 重新构图，输出 1080 × 1620 无损 WebP。画面由基本形状、贝塞尔曲线和分层色块组成。中英文名称与编号由字体排印。牌背旋转 180° 后与原图逐像素相同。从 1.1.0 起，牌包内的牌背由 `back()` 绘制。商店封面与清单缩略图继续沿用 `cover()` 绘制的初版无字图案。

## 1.4.0 手部返工

以 1.2.0 为底重新检查 78 张牌面，撤销 1.3.0 对手部的 60 处精修。这次以“正常牌面尺寸下不显得错误”为准：不从袖口、器物或遮挡中补画手，不增加指节、指甲和分开的手指；只有确实会读错的手才用遮挡或简化轮廓处理。

交接任务分 16 批，每批最多 5 张，先看 360 × 540 的正常尺寸，再看 160 × 240。复核后 78 张都保留 1.2.0 原样，未新增手部细节。握持仍然由器物与手的前后遮挡表达；牌面主体、配色、牌名和牌义继续沿用 1.2.0。

## 1.2.0 插画精修

重新绘制了 78 张牌面与牌背，保留编号、牌名、文字区和正逆位解读。人物的下颌随头部转动，颈根固定在衣领内。手臂先绘至腕部，握持时再按前后关系绘制器物与手指。每次导出小牌，程序会核对花色与器物件数。

在本地成品目录中可进入 `绘制源文件`，运行 `python3 render.py /tmp/prism-proof.jpg 300 4 0 17 42 59` 查看校样，或运行 `python3 build.py /tmp/prism-proof --jobs 3` 生成全套图稿和牌组数据。商店清单与 ZIP 的构建、验证需在商店仓库中执行。

## 文件

- `art.py` 定义调色板和通用绘图函数。`major.py`、`minor.py` 分别绘制大牌与小牌。`reverse.py` 单独绘制牌背的星眼、罗盘、日月和镶边。`render.py` 负责牌名、牌背对称、封面和校样。
- `牌义.txt` 每行依次为牌名、关键词、画面提示、正位标题与解读、逆位标题与解读。
- `实战解牌.txt` 每行依次为牌名、感情正位、感情逆位、工作正位、工作逆位。
- `双牌案例.txt` 每行依次为本牌、情境、第二张牌、第二张方向、本牌正位解读、本牌逆位解读。两例中第二张的方向保持一致。
- 三份文本均为 UTF-8，以半角竖线分隔。每份 78 行，先排大阿卡纳，再按权杖、圣杯、宝剑、星币排列。牌义正文使用陈述句，标题和换行由 `readings.py` 生成。仓库查阅版由 `guide.py` 使用同一份文字生成。

## 校样和构建

从商店仓库根目录运行。需要 Python 3、Pillow（含 WebP）、NumPy、CairoSVG、系统 Cairo 和 Noto Serif CJK SC。默认字体文件为 `/system/fonts/NotoSerifCJK-Regular.ttc`，字面序号为 2。可通过 `PRISM_FONT` 和 `PRISM_INDEX` 覆盖。若使用独立的简体中文字体文件，序号通常为 0。字体、渲染器和编码器版本会影响成图。

```sh
python3 tools/prism78/readings.py
python3 tools/prism78/render.py /tmp/prism-proof.jpg 300 4 0 17 42 59
python3 tools/prism78/build.py /tmp/prism-proof
```

校样命令的末尾依次是单张宽度、列数和从 0 开始的牌号。最后一条命令会在临时目录写入全套成品，方便复核。发布新内容前，在 `build.py` 中调整版本与日期，保留已经发布的 ZIP，并同步商店首页的版本、体积和链接。

```sh
python3 tools/prism78/build.py .
python3 tools/build_catalog.py --only prism78
python3 tools/build_catalog.py --check
python3 tools/prism78/check-pack.py
```

只有文字变更且已有完整牌图时，可以在第一条命令后加 `--text-only`。打包检查涵盖图像去重、无损格式、尺寸、牌背对称、牌号与花色、牌例、声明、查阅版、清单长度与 SHA-256。牌义和图稿的使用范围见随包声明。

## 猫卡页面验证

`check-catcard.cjs` 使用临时浏览器配置，需 Node.js、playwright-core 和 Chromium。将 `CATCARD_WWW` 指向猫卡的 `app/www` 绝对路径，`CHROMIUM` 指向浏览器可执行文件。可用 `SHOT_DIR` 指定截图目录。

```sh
node tools/prism78/check-catcard.cjs
CATCARD_STORE_LIVE=1 node tools/prism78/check-catcard.cjs
```

第一条命令读取本地清单与牌包，第二条从已发布的商店刷新清单并安装。两轮均另测本地 ZIP 导入。测试在 390 和 320 像素宽的页面检查离线重开、图像解码、牌义、抽牌、翻面、拖动、放大及正文排版。Android 原生文件选择器由测试替身模拟。
