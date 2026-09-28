# 使用与安装

[返回首页](../README.md)

## 先查找适合的技能

打开[分类总览](../catalog/README.md)，根据用途选择技能。完整文件条目链接到原始 `SKILL.md`；获取索引条目链接到原插件的说明。

## 使用个人目录技能

复制一个技能的完整目录，包括 `SKILL.md`、`references/`、`scripts/`、`assets/` 等同级配套文件，放到你的 Codex 用户技能目录。默认位置为 `~/.codex/skills/<技能名>/`；Windows 通常为 `%USERPROFILE%\.codex\skills\<技能名>\`。

例如，将本仓库 `skills/cooking/chef-assistant/` 整个目录复制为 `~/.codex/skills/chef-assistant/`。分类层级只用于仓库组织，不要把所有分类目录直接当作一个技能安装。已有同名技能时先比较文件，避免覆盖本地修改。

在新的 Codex 会话中确认技能出现在可用列表，再使用技能名称说明任务。具体依赖请先阅读对应 `SKILL.md`。

## 使用插件技能

优先通过 Codex 的插件入口安装对应原插件，以配置其工具、授权与运行环境。

本仓库 `plugins/` 保留了 5 组插件的快照目录，包含技能引用的配套资料以及原始插件元数据。它们用于阅读、研究、对比和按许可复用；不能保证直接复制一个 `SKILL.md` 即可运行完整插件。安装与授权应按原插件说明进行。

- Build iOS Apps：部分功能依赖 macOS、Xcode、模拟器和 XcodeBuildMCP。
- HyperFrames / Remotion：需要对应 CLI、Node.js 及视频工作流所需工具，具体版本以技能说明为准。
- Vercel：部分功能依赖 Vercel 账号、关联应用或 CLI。
- Superpowers：部分流程涉及代理、Git 和测试命令，须适配当前运行环境。
- StyTrix 个人技能：需要 StyTrix MCP/CLI、账号及相关服务授权。

Figma、Product Design、Sites 与 Plugin Management 的正文未收录。请从[对应获取索引](../catalog/plugins/)安装原插件。

## 维护和校验

`catalog/skills.json` 记录收录范围与分组，`catalog/files.json` 记录复制文件的 SHA-256 校验值。校验值针对原始字节；Git 的 `.gitattributes` 对归档目录禁用换行转换，避免不同系统签出时破坏字节一致性。

更新时应同时更新原始文件、版本信息、分类索引和校验清单。完成文件归档检查不代表已在所有外部服务和平台逐项执行这些技能。
