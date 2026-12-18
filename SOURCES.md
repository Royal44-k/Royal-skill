# 来源与版本

本机盘点日期：2026-12-18。

## 盘点范围

- 扫描 Codex 用户技能目录、兼容技能目录、系统内置技能和本机插件缓存，共 218 份 `SKILL.md`。合并同一命名空间的多版本后，识别出 217 个入口。
- 按普通技能名和插件限定名匹配既有索引。原索引保留，仓库里已有的技能继续使用原归档版本。兼容入口和已合并的入口见[分类索引](catalog/README.md#关联技能)。
- “会话可用”表示整理时位于当前 Codex 会话的技能清单。“仅在本机目录或缓存发现”表示盘点发现的额外入口。“既有归档”沿用历史索引。
- “本机版本”来自安装与缓存。“归档基准”是现有插件组开始归档时的版本。每项技能实际收录版本见 `catalog/skills.json` 的 `sourceVersion` 字段。

- 本次补查项目内技能包及配套文件，见[项目技能清单](catalog/projects.md)。上面的 218 / 217 是 2026-12-16 的原盘点计数。

## 系统和个人目录

- 系统内置：见 [OpenAI Skills](https://github.com/openai/skills/tree/main/skills/.system) 与[系统目录](catalog/system.md)。
- 个人目录包含用户自建和第三方技能。相应的来源与许可随技能或在[许可说明](THIRD_PARTY_NOTICES.md)中记录。

## 插件

| 插件 | 归档基准 | 本机版本 | 许可声明 | 数量 | 来源 |
| --- | --- | --- | --- | --- | --- |
| build-ios-apps | 0.1.2 | 0.1.2 | MIT | 9 | [公开来源](https://github.com/openai/plugins) |
| canva | 17.0.5 | 17.0.5 | Apache-2.0 | 4 | [公开来源](https://github.com/openai/plugins/tree/main/plugins/canva) |
| cloud-environment | 0.2.6 | 0.2.12、0.2.6 | not-declared | 2 | [公开来源](https://developers.openai.com/codex/cloud) |
| computer-use | 26.1209.22210 | 26.1209.22210 | Proprietary | 1 | Codex 原插件 |
| defense-factory | 0.1.17 | 0.1.19、0.1.17 | Proprietary | 25 | [公开来源](https://openai.com/index/introducing-codex-security/) |
| documents | 26.1123.11515 | 26.1123.11515 | MIT | 1 | Codex 原插件 |
| figma | 13.0.0 | 28.0.0、26.0.0 | not-declared | 19 | [公开来源](https://www.figma.com) |
| hyperframes | 0.1.2 | 0.1.2 | Apache-2.0 | 5 | [公开来源](https://github.com/heygen-com/hyperframes) |
| openai-templates | 0.1.1 | 0.1.1 | Proprietary | 20 | Codex 原插件 |
| pages | 0.1.50 | 0.1.50 | Proprietary | 5 | [公开来源](https://chatgpt.com/) |
| pdf | 26.1123.11515 | 26.1123.11515 | MIT | 1 | Codex 原插件 |
| plan | 0.44.1 | 0.44.1 | not-declared | 1 | Codex 原插件 |
| plugin-management | 0.1.0 | 0.1.2-proactive.1 | Proprietary | 1 | Codex 原插件 |
| presentations | 26.1123.11515 | 26.1123.11515 | MIT | 1 | Codex 原插件 |
| product-design | 0.1.56 | 0.1.57 | Proprietary | 10 | Codex 原插件 |
| remotion | 1.0.7 | 4.0.544 | MIT | 13 | [公开来源](https://github.com/remotion-dev/remotion) |
| runway | 1.6.3 | 1.6.5、1.6.3 | not-declared | 2 | [公开来源](https://runwayml.com/) |
| sites | 0.1.71 | 1.1.7 | Proprietary | 5 | [公开来源](https://chatgpt.com/) |
| spreadsheets | 26.1123.11515 | 26.1123.11515 | MIT | 2 | Codex 原插件 |
| suno | 0.1.1 | 0.1.1 | not-declared | 1 | [公开来源](https://suno.com/) |
| superpowers | 6.4.2 | 7.1.0 | MIT | 15 | [公开来源](https://github.com/obra/superpowers) |
| template-creator | 26.1123.11515 | 26.1123.11515 | Proprietary | 1 | Codex 原插件 |
| vercel | 0.21.4 | 0.54.1 | Apache-2.0 | 62 | [公开来源](https://github.com/vercel/vercel-plugin) |
| video-tool | 0.3.5 | 0.3.6、0.3.5 | Proprietary | 1 | [公开来源](https://chatgpt.com/) |
| visualize | 1.1.0 | 1.1.1、1.1.0、1.0.132 | Proprietary | 1 | Codex 原插件 |
| work-pets | 0.1.6 | 0.1.10、0.1.6 | Proprietary | 3 | Codex 原插件 |
| write-like-me | 0.1.1 | 0.1.1 | Proprietary | 1 | Codex 原插件 |
