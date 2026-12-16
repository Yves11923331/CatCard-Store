# 猫卡牌组商店 · CatCard-Store

猫卡 App 的独立牌组商店。App 牌库页的「✦ 商店」按钮（独立弹窗）从这里读取 `catalog.json`，
按需下载牌组 ZIP，校验 SHA-256 后保存到本机；下载完成后离线可用。

> **后续 AI / 维护者先读**：[光锥名录](光锥名录.md) 记录已经做好的光锥编号；[光锥制作与更新说明](光锥制作与更新说明.md) 记录上游来源、牌义/牌面加工规则、更新步骤和常见坑。先查名录，避免重复制作和摸索。

> **第三方素材声明**：本仓库包含《崩坏：星穹铁道》相关的个人非商业同人二创
> （命途牌组、光锥牌组）。这些素材不属于 MIT 许可范围，权利归米哈游及原权利人所有。
> 完整条款见 [NOTICE](NOTICE)、[decks/mingtu/RIGHTS.md](decks/mingtu/RIGHTS.md) 与各光锥牌组的 `decks/lightcone*/RIGHTS.md`。
> 本项目与米哈游无关联、未获授权；如有侵权请联系 **yi1091080191@gmail.com**
> 或在仓库开 Issue，确认后会下架相关牌组并移除对应源文件、下载包和封面。

## 商店地址

- 目录：<https://yves11923331.github.io/CatCard-Store/catalog.json>
- 当前牌组：命途牌组（mingtu）73 张；光锥牌组四套：全部 172 张、三星 25 张、四星 74 张、五星 73 张；紫薇星曜（ziwei28，1.1.1）28 张纯字牌。命途为 1.0.0；四套光锥为 1.0.1（牌义只保留光锥故事，移除技能与战斗数值文本）

## 仓库结构

```
decks/<id>/         牌组源数据（不直接供 App 下载）
  deck.json         内置格式的牌组数据（图片引用 assets/deckimg/<id>/<file>）
  meta.json         商店信息：version/order/author/tags/summary/cover/license/attribution/minAppVersion
  faces/            牌面图；_back.jpg 为牌背图
  RIGHTS.md         该牌组的权利与素材声明（第三方素材必须提供）
packs/<id>/<ver>.zip  App 下载的导出格式牌组包
  manifest.json     kind=moka-deck-v1；图片改为 images/ 内的相对路径
  images/           牌面与牌背图
  NOTICE / RIGHTS.md  随包附带的版权声明
covers/<id>.jpg     商店卡片封面（480×720）
catalog.json        商店清单（由脚本生成，不手改）
tools/build_catalog.py  生成下载包与清单
光锥名录.md          已有光锥的编号、牌名、命途与所属牌组
光锥制作与更新说明.md  后续制作/更新光锥的操作说明
```

## 添加或更新一副牌组

1. 在 `decks/<id>/` 放入 `deck.json`、`meta.json`、`faces/` 和 `RIGHTS.md`。
   - `meta.json` 的 `id` 必须等于 `deck.json` 的 `key`；
   - `meta.json` 必须填写 `author`、`license`、`attribution`、`version`、`order`、`cover`、`summary`、`tags`、`minAppVersion`；
   - `order` 是商店里的展示顺序（整数，小的在前；相同则按 id 排）；不填写会排到最后；
   - 第三方素材必须如实说明来源、权利人、是否获得授权、是否为重绘/AI 辅助，并保留下架联系方式；
   - 牌面图放 `decks/<id>/faces/`，牌背图命名 `_back.jpg`（或 `.png` / `.webp`）。
2. 封面放 `covers/<id>.jpg`（2:3，建议 480×720 或更大）。
3. 运行：

   ```sh
   python3 tools/build_catalog.py          # 生成 packs/<id>/<version>.zip 与 catalog.json
   python3 tools/build_catalog.py --check  # 校验包与清单一致
   python3 tools/build_catalog.py --only lightcone,lightcone3,lightcone4,lightcone5  # 只重打指定牌组
   ```

   光锥四套共用根 `NOTICE`；只更新光锥时用 `--only` 只重打四套，避免连带重打 `mingtu`。完整步骤见 [光锥制作与更新说明](光锥制作与更新说明.md)。

4. 提交改动并推送到 GitHub；Pages 会自动发布新清单。App 商店点「刷新」即可看到。
5. 修改已有牌组时必须递增 `version`（App 不会自动覆盖已安装牌组；商店会重新下载安装为新的副本）。

单包大小限制 **20 MB**（App 端当前上限）；超过时先压缩图片或拆分牌组。
牌组卡数上限 500 张。

## 下架与删除

1. 在 `catalog.json` 源（`decks/<id>/`）中移除该牌组目录或将其从清单移除；
2. 同时删除对应的 `packs/<id>/`、`covers/<id>.jpg`（避免旧链接继续可下载）；
3. 重新生成并提交，Pages 更新后 App 刷新列表即可。

用户已经安装到本机的牌组不会被远程删除；App 商店不提供远程卸载。

## 安全约定

- App 只允许从 `https://yves11923331.github.io/CatCard-Store/` 下载；
- 下载后校验大小与 SHA-256，校验失败不会安装；
- 牌组包只接受 `manifest.json` + `images/`；拒绝路径穿越、未知格式和超限文件；
- 不执行牌组包内的脚本；牌组文本在界面中做 HTML 转义。

## 许可

- 本仓库自行编写的脚本（`tools/`）采用 [LICENSE](LICENSE) 中的 MIT 许可；
- `decks/`、`packs/`、`covers/` 中的牌组内容与图片不适用 MIT；第三方素材按
  [NOTICE](NOTICE) 与各牌组 `RIGHTS.md` 的条款使用，未经授权不得商用。
