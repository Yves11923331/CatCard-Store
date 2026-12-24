# 光锥与紫薇星曜制版

在商店仓库根目录运行。脚本使用 Python 3、CairoSVG、系统 Cairo、NumPy 和支持 WebP 的 Pillow，无需联网和字体。此版制图使用 CairoSVG 2.9.1、Cairo 1.18.0、NumPy 2.4.6、Pillow 13.0.0。换平台或编码器后，先核对成图。

```sh
python3 tools/backs/render.py --dest /tmp/catcard-proof
python3 tools/backs/render.py ziwei28
python3 tools/backs/render.py lightcone lightcone3 lightcone4 lightcone5
```

省略牌组名时绘制五副。省略 `--dest` 时写回仓库。脚本只输出图稿、安装用图和封面，不修改清单或 ZIP。

- 四款光锥共用 `lightcone.py` 中的原版坐标。主星位于 (50, 66)，轨道倾斜 24°。各版颜色和下端星数分别设定。制版时在矢量图稿上叠加星尘和辉光。
- 紫薇牌背由 `ziwei28.py` 绘制。黑底金线北斗，环外 28 颗宿珠对应二十八张牌；1.4.1 起提亮金线并整体加粗，补内圈珠点边饰与双轨星轨。边框、四芒星与北斗坐标放在 `goldline.py`，牌面底图共用。
- `tree.py` 生成紫薇按星类分幅的牌面（`face-north/south/sun/moon/aux/sha/coin/comet/sihua.svg` 与对应 `faces/*.webp`）。每张牌引用所属星类的底图，打包按实际用到的图保存。星名与关键词由猫卡排在 40% 和 60% 的位置；类别文字由系统字体 Noto Serif CJK SC 排进底图。调图后检查默认 100 px 牌宽和放大效果。
- 每副只保留一个安装用牌背 `faces/_back.png`。同目录如有旧版 `_back.jpg`，构建脚本会优先选用它。

发布前先按[维护指南](../../维护指南.md)更新版本与声明。只重打有变动的牌组，旧 ZIP 和原图分片原样保留。

```sh
python3 tools/build_catalog.py --only lightcone,lightcone3,lightcone4,lightcone5,ziwei28
python3 tools/build_catalog.py --check
python3 tools/build_originals.py --check
```

图稿与输出图像的使用条件见 [NOTICE](../../NOTICE) 和各牌组的 RIGHTS.md。
