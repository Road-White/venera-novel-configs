# Venera 小说源配置

个人维护的 Venera 小说来源目录。[`index.json`](index.json) 使用版本 1 的 JSON 格式，记录可导入的来源、目录地址、授权说明和人工复核状态。小说书架直接读取这份配置，漫画源使用独立的 [Venera 漫画源配置仓库](https://github.com/Road-White/venera-comic-configs)。

## 在 Venera 中导入

打开「小说书架」→「小说来源」，任选一种方式。

- **通过 URL 导入**：点「导入书源 URL」，粘贴下方地址，点「获取配置」。
- **通过文件导入**：先保存 [原始 JSON 文件](https://raw.githubusercontent.com/Road-White/venera-novel-configs/main/index.json)，再点「导入来源 JSON」，从系统文件选择器打开它。已保存的文件可离线导入。

```text
https://raw.githubusercontent.com/Road-White/venera-novel-configs/main/index.json
```

在确认窗口查看来源列表。「导入」会替换整个目录。如果设备已有来源且新配置可合并，可以点「添加新来源」保留原有条目。URL 导入只请求配置文件。浏览目录、打开章节或下载符合条件的开放授权文本需要在应用中另行确认。

## 当前来源

| 来源 | 状态 | 内容 |
| --- | --- | --- |
| Venera 原创小说示例 | 已启用 | 两章原创示例，用于测试目录、章节列表和阅读流程。[示例及授权说明](https://github.com/Road-White/venera/blob/b44994424fa4f62a8fcfc03de2da9d51200fb76b/examples/novel-source/README.md) |
| 公版经典 | 已启用 | 收录《阿Ｑ正傳》《狂人日記》和《爱丽丝梦游仙境》的固定 GITenberg 版本。每本有一个「完整正文」条目，打开后读取原始文本及附带许可。公版状态以美国为范围，使用前请核实所在地的法律及对应版本许可。[版本、许可与复核记录](classics/README.md) |
| Project Gutenberg | 已禁用 | 保留官方 OPDS 1 目录作为参考。当前 Venera 可预览符合条件的 OPDS 2 来源，OPDS 1 条目保持停用。[官方目录说明](https://www.gutenberg.org/ebooks/offline_catalogs) · [使用条款](https://www.gutenberg.org/policy/terms_of_use) |

## 支持的阅读方式

- **章节 JSON（`chapter-json`）**：书目和章节列表均使用版本 1 的 JSON。书目条目包含 `id`、`title`、`author`、`chaptersUrl`，章节条目包含 `id`、`title`、`textUrl`。相对链接以所在的元数据文件为基准，要求使用同源 HTTPS，正文为 UTF-8。应用按用户确认的操作读取对应的书目、章节列表或正文。
- **OPDS 2（`opds2`）**：已启用且复核有效的来源可在确认后预览目录元数据。目录里明确提供的同源开放授权 `text/plain` 链接，经另行确认后可将最多 5 MiB 的 UTF-8 TXT 导入本地书架。请按各来源条款访问。

## 维护与验证

新增或更新来源时，先人工核对目录地址、当地可适用的授权和来源条款，再设置启用状态并填写 UTC 日期 `lastReviewed`。更新公版书目版本时，同时更新固定提交地址、复核记录和配置版本号。

```sh
python3 -m unittest discover -s tests
python3 validate.py
```

校验脚本检查目录版本、字段、键唯一性和 HTTPS 地址格式。目录最多包含 200 个来源，文件上限为 256 KiB。启用条目的人工复核有效期为 90 天。每周 CI 只校验元数据，无需访问第三方书目或正文。仓库只保存配置、元数据和复核记录。
