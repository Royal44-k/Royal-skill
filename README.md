# Royal Skill

个人 Codex 技能收藏与中文分类索引。整理快照：**2026-09-28**。

本仓库覆盖当前会话中可用的 **136 项非系统技能**：**18 项个人目录技能**与 **118 项插件技能**。其中 **113 项保存完整文件**，**23 项提供用途简介和原插件获取入口**。

## 快速导航

- [全部 136 项技能，按用途浏览](catalog/README.md)
- [使用与安装说明](docs/USAGE.md)
- [来源、版本与收录范围](SOURCES.md)
- [第三方许可说明](THIRD_PARTY_NOTICES.md)
- [机器可读技能清单](catalog/skills.json)
- [原始文件 SHA-256 清单](catalog/files.json)

## 按用途查找

| 分类 | 数量 | 内容 |
|---|---:|---|
| 烹饪、菜谱与膳食管理 | 10 | [查看技能](catalog/README.md#cooking) |
| 服装与时尚设计 | 2 | [查看技能](catalog/README.md#fashion) |
| 界面与产品设计 | 22 | [查看技能](catalog/README.md#design) |
| 软件开发与工程实践 | 16 | [查看技能](catalog/README.md#engineering) |
| 研究与技能管理 | 3 | [查看技能](catalog/README.md#research) |
| iOS 与 SwiftUI 开发 | 9 | [查看技能](catalog/README.md#ios) |
| 视频与动画制作 | 17 | [查看技能](catalog/README.md#video) |
| 网站、前端与云服务 | 57 | [查看技能](catalog/README.md#web) |

## 个人目录技能

这些技能来自个人技能目录；“个人目录”表示安装位置，不表示全部由仓库维护者原创。

| 技能 | 用途 | 收录方式 |
|---|---|---|
| [`chef-assistant`](skills/cooking/chef-assistant/SKILL.md) | 烹饪指导、食物科学与风味搭配 | 完整文件 |
| [`create-recipe`](skills/cooking/create-recipe/SKILL.md) | 交互式创建 Cooklang 菜谱 | 完整文件 |
| [`culinary-service-expert`](skills/cooking/culinary-service-expert/SKILL.md) | 美食与家庭厨艺服务的市场研究、产品策划和体验设计 | 完整文件 |
| [`recipe-generator`](skills/cooking/recipe-generator/SKILL.md) | 生成详细菜谱、食谱配方与烹饪教程 | 完整文件 |
| [`manage-pantry`](skills/cooking/manage-pantry/SKILL.md) | 管理厨房库存、临期食材与可制作菜谱 | 完整文件 |
| [`meal-plan`](skills/cooking/meal-plan/SKILL.md) | 规划每周餐单并汇总采购需求 | 完整文件 |
| [`scale-recipe`](skills/cooking/scale-recipe/SKILL.md) | 按用餐人数调整菜谱用量 | 完整文件 |
| [`search-recipes`](skills/cooking/search-recipes/SKILL.md) | 按食材、标签和文本搜索菜谱 | 完整文件 |
| [`shopping-list`](skills/cooking/shopping-list/SKILL.md) | 根据一份或多份菜谱生成购物清单 | 完整文件 |
| [`validate-recipes`](skills/cooking/validate-recipes/SKILL.md) | 检查 Cooklang 菜谱的语法与格式 | 完整文件 |
| [`fashion-sketch-cn`](skills/fashion/fashion-sketch-cn/SKILL.md) | 制作服装技术规格包、尺寸表、面料和物料清单 | 完整文件 |
| [`stytrix`](skills/fashion/stytrix/SKILL.md) | 通过 StyTrix 进行服装、面料、模特与造型设计 | 完整文件 |
| [`frontend-design`](skills/design/frontend-design/SKILL.md) | 设计具有明确视觉风格的前端界面 | 完整文件 |
| [`ui-ux-pro-max`](skills/design/ui-ux-pro-max/SKILL.md) | Web、移动端和桌面端 UI/UX 设计参考与检索 | 完整文件 |
| [`pet-iot-product-expert`](skills/design/pet-iot-product-expert/SKILL.md) | 宠物智能硬件与物联网照护产品研究、设计和验收 | 完整文件 |
| [`springboot-fullstack-engineering`](skills/engineering/springboot-fullstack-engineering/SKILL.md) | Spring Boot 全栈开发、测试与发布准备 | 完整文件 |
| [`research`](skills/research/research/SKILL.md) | 基于可信一手来源开展研究并整理证据 | 完整文件 |
| [`find-skills`](skills/research/find-skills/SKILL.md) | 查找和安装适合任务的技能 | 完整文件 |

## 插件技能

| 插件 | 版本 | 数量 | 收录方式 |
|---|---|---:|---|
| [build-ios-apps](plugins/build-ios-apps/skills) | 0.1.2 | 9 | 完整文件 |
| [figma](catalog/plugins/figma.md) | 13.0.0 | 14 | 获取索引 |
| [hyperframes](plugins/hyperframes/skills) | 0.1.2 | 5 | 完整文件 |
| [product-design](catalog/plugins/product-design.md) | 0.1.56 | 5 | 获取索引 |
| [remotion](plugins/remotion/skills) | 1.0.7 | 12 | 完整文件 |
| [sites](catalog/plugins/sites.md) | 0.1.71 | 3 | 获取索引 |
| [superpowers](plugins/superpowers/skills) | 6.4.2 | 15 | 完整文件 |
| [vercel](plugins/vercel/skills) | 0.21.4 | 54 | 完整文件 |
| [plugin-management](catalog/plugins/plugin-management.md) | 0.1.0 | 1 | 获取索引 |

## 目录结构

```text
Royal-skill/
├── skills/                   # 18 项个人技能，按用途分类
├── plugins/                  # 5 组插件的完整技能及配套资源
├── catalog/
│   ├── README.md             # 136 项中文分类索引
│   ├── skills.json           # 名称、用途、路径、来源与版本
│   ├── files.json            # 原始文件校验值
│   └── plugins/              # 4 组插件的获取索引
├── docs/USAGE.md             # 使用与安装说明
├── SOURCES.md                # 快照来源和范围
└── THIRD_PARTY_NOTICES.md     # 原作者与许可说明
```

## 收录原则

- 保留技能原文及其脚本、模板、参考资料；不改写原技能的行为规则。
- 不包含系统内置技能、凭据、个人配置、Git 历史和运行缓存。
- Figma 未附明确许可证；Product Design、Sites 和 Plugin Management 标注专有许可。这四组共 23 项仅提供获取索引。
- 插件技能可能依赖 MCP 服务、关联应用、授权或专门运行环境；单独复制文件不会安装这些服务。
- 本仓库是一个版本快照，不自动跟随上游更新。第三方文件继续遵循各自的许可。
