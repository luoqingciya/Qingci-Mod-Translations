# 清辞模组译名库

[清辞启动器](https://github.com/luoqingciya/Qingci-Craft-Launcher) 使用这三张表显示 Modrinth 模组的中英文名称、转换中文搜索词和显示中文分类。维护词条只需修改 JSON。合并到 main 后，GitHub Actions 会校验并发布新数据，无需重发启动器。

[最新数据包](https://github.com/luoqingciya/Qingci-Mod-Translations/releases/latest/download/translations.json) · [版本清单](https://github.com/luoqingciya/Qingci-Mod-Translations/releases/latest/download/manifest.json) · [历史版本](https://github.com/luoqingciya/Qingci-Mod-Translations/releases)

## 如何补充译名

| 文件 | 键 | 值 | 示例 |
|---|---|---|---|
| [mod-zh.json](data/mod-zh.json) | Modrinth 项目 slug | 中文显示名 | `sodium` → `钠` |
| [mod-search-aliases.json](data/mod-search-aliases.json) | 玩家常用搜索词 | 英文关键词 | `小地图` → `minimap` |
| [mod-categories-zh.json](data/mod-categories-zh.json) | Modrinth 分类 ID | 中文标签 | `optimization` → `优化` |

1. 从 Modrinth 项目网址确认 slug。比如 [Sodium](https://modrinth.com/mod/sodium) 的 slug 是 `sodium`。仅翻译名称，保留必要的英文品牌名。
2. 修改相应文件。搜索词单独维护，可将多个中文词指向同一个英文关键词。分类 ID 与启动器的 19 个分类一致，只修改显示文字。
3. 使用 UTF-8 保存，提交 Pull Request。重复键、空值、非法 slug、分类增减、格式错误和超限包均会阻止发布。

本地用 Python 3.10 或更高版本运行，无需安装第三方包。

```sh
python3 -m unittest discover -s tests -v
python3 scripts/build.py 2026.12.27.1
```

## 自动发布

Pull Request 只执行校验。main 上更新数据、打包脚本或工作流后自动发布，也可以从 Actions 手动运行 Translations。发布使用 GitHub 提供的临时令牌。客户端匿名下载，数据和应用各自维护发布记录。

版本号为 UTC 日期加工作流运行编号，例如 `2026.12.27.1`。同一工作流重跑会核对已发布的内容。修正错误时，请提交修订或回退数据并发布新版本，保留旧版附件。

| 附件 | 内容 |
|---|---|
| `manifest.json` | `schema`、`version`、`size`（数据包字节数）和 `sha256`（小写十六进制） |
| `translations.json` | `schema`、`version`、`names`、`aliases`、`categories` |

两个附件的格式版本均为 1。客户端先拉取最新清单，再根据清单版本从 `releases/download/v<version>/translations.json` 获取固定版本。三张表在同一份 JSON 内，生成时按键排序，字节数和摘要都包含结尾换行。包大小上限为 16 MiB。

## 数据来源与许可

初始三张表逐字节保留自[启动器公开历史快照 3b7314a](https://github.com/luoqingciya/Qingci-Craft-Launcher/tree/3b7314ad408b0f0a780ae72ae282e5f8f72b9b52/assets/data)。包含 14 个译名、16 条搜索别名和 19 个分类，与[首次远端托管记录](https://github.com/luoqingciya/Qingci-Craft-Launcher/pull/108)中的数量一致。旧制品服务现已无法访问，迁出启动器仓库后的独立变更尚无法核对。

Copyright (C) 2026 luoqingci。沿用原项目 [GPL-3.0-only](LICENSE) 及[第 7 条附加条款](ADDITIONAL-TERMS.md)。
