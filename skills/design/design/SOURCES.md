# Design · 设计方法来源索引

这套手册将设计问题、示例和验收步骤编写为原创中文指引。各模块可以独立阅读。下面的链接用于核对出处、深入学习或另行选用外部技能。上游插件、模型服务、字体、图像和品牌资产各有自己的许可与使用条件。

| 我现在要做什么 | 先读哪一组 |
|---|---|
| 定页面风格、做一套品牌图或演示主题 | [Claude 创作技能](#claude-创作技能) |
| 建立团队设计系统、评审和交接 | [Claude 产品设计流程](#claude-产品设计流程) |
| 把设计稿做成网页并验证交互 | [OpenAI 与 Vercel](#openai-与-vercel) |
| 改善页面辨识度、布局或动效细节 | [创作者与社区项目](#创作者与社区项目) |
| 查验移动端、游戏、教学、视频、中文排版或印前细节 | [按媒介查规范](#按媒介查规范) |

## Claude 创作技能

六项核心创作技能已保存为[固定版本的离线原文](upstream/anthropic-creative/SNAPSHOT.md)，并按创作问题整理成[中文方法和跨媒介案例](modules/claude-creative-methods.md)。快照保存说明和许可，字体、脚本与其他制作素材按任务从上游取得。

这些名称来自 Anthropic 官方示例仓库。下载、再分发或引用上游代码时，查看所选版本技能目录内的许可。例如 `frontend-design` 和 `pptx` 本次核对的许可文件均写明 Apache 2.0。[技能目录](https://github.com/anthropics/skills/tree/main/skills) · [frontend-design 许可](https://raw.githubusercontent.com/anthropics/skills/main/skills/frontend-design/LICENSE.txt) · [pptx 许可](https://raw.githubusercontent.com/anthropics/skills/main/skills/pptx/LICENSE.txt)

| 上游名称 | 推荐用途 |
|---|---|
| `frontend-design` | 为界面确定可辨认的构图、字体和交互语气。用真实内容测试视觉方案，再看实际渲染效果。[官方设计方法说明](https://claude.com/resources/articles/improving-frontend-design-through-skills) |
| `canvas-design`、`algorithmic-art` | 前者用于海报等静态构图，后者通过规则和随机种子探索生成图形。适合发展封面、纹样和系列视觉。[静态构图](https://github.com/anthropics/skills/tree/main/skills/canvas-design) · [生成图形](https://github.com/anthropics/skills/tree/main/skills/algorithmic-art) |
| `brand-guidelines`、`theme-factory` | 前者展示 Anthropic 自家品牌规范如何应用；后者演示如何把颜色、字体组合为主题。自己的品牌应使用自己的资产和令牌。[官方技能目录](https://github.com/anthropics/skills/tree/main/skills) |
| `web-artifacts-builder`、`webapp-testing`、`pptx` | 分别参考交互原型、浏览器实际操作验证、演示文件渲染检查。课件的学习目标与练习证据另见下方 IES 指南。[官方技能目录](https://github.com/anthropics/skills/tree/main/skills) · [PPTX 工作流](https://github.com/anthropics/skills/blob/main/skills/pptx/SKILL.md) |

## Claude 产品设计流程

这组技能的[离线原文与版本记录](upstream/anthropic/SNAPSHOT.md)随包提供，可由 [Design 入口](SKILL.md) 按任务选取。

Anthropic 的 Knowledge Work Plugins 另有一组面向设计团队的技能。做调研时，从 `user-research` 进入 `research-synthesis`；做评审时，按问题选择 `design-critique`、`accessibility-review` 或 `ux-copy`；沉淀规范与交付开发时，参考 `design-system` 和 `design-handoff`。这些是该仓库中可核对的七个目录名。[Anthropic 官方设计技能目录](https://github.com/anthropics/knowledge-work-plugins/tree/main/design/skills)

若团队已有产品代码或视觉规范，Claude Academy 的教程演示了怎样提取设计系统、明确由谁维护，以及设计系统更新后如何同步。手册借鉴其“保留规范来源、指定维护人、核实作品所用版本”的思路。运行 Claude 产品内的同步和分享功能需另行满足该产品的账户条件。[Claude Academy 设计系统教程](https://academy.claude.com/tutorials/create-a-design-system-with-claude)

## OpenAI 与 Vercel

| 来源 | 适合查什么 |
|---|---|
| OpenAI Frontend Skill | 学习图像层级、视觉方向、页面叙事和对照截图。官方历史仓库固定版本附完整技能与许可，文章附实例。[官方指南](https://developers.openai.com/blog/designing-delightful-frontends-with-gpt-5-4) · [固定历史版](https://github.com/openai/skills/tree/30444aed500c00c85294d12074f6e3ee794f808a/skills/.curated/frontend-skill) |
| OpenAI Build Web Apps | `frontend-app-builder` 从概念图走到界面，`frontend-testing-debugging` 处理渲染、交互和响应式问题。插件清单标明 MIT。[官方技能目录](https://github.com/openai/plugins/tree/main/plugins/build-web-apps/skills) · [插件清单](https://raw.githubusercontent.com/openai/plugins/main/plugins/build-web-apps/.codex-plugin/plugin.json) |
| OpenAI Product Design | 适合探索选项、审视用户流程、将选定图稿实现为原型。官方清单标明 Proprietary，可用性随套餐和工作区设置变化。[产品目录](https://openai.com/business/plugins/product-design/) · [插件清单](https://github.com/openai/plugins/blob/main/plugins/product-design/.codex-plugin/plugin.json) |
| Vercel Web Interface Guidelines | 查键盘与焦点、表单、动效以及界面文案。`web-design-guidelines` 技能随附固定版本的检查规则，可定位到具体代码行。[团队规范](https://github.com/vercel-labs/web-interface-guidelines) · [技能原文](https://raw.githubusercontent.com/vercel-labs/agent-skills/main/skills/web-design-guidelines/SKILL.md) |

## 创作者与社区项目

以下为 2026 年 12 月 1 日查阅的整仓关注数。精确值取自链接中 GitHub API 的 `stargazers_count`；Remotion 使用仓库页面的约数。选用时依据项目是否解决眼前的问题。

| 项目 / 关注数 | 实际适用场景 |
|---|---|
| UI UX Pro Max · 156,543 | 比较适合某一产品的字体、色彩和布局候选，再用自己的品牌约束和真实内容筛选。仓库标注 MIT。[仓库](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) · [API](https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill) |
| Taste Skill · 123,911 | 为品牌网页确定艺术方向、选择有辨识度的图像，并在浏览器检查效果。当前主仓的技能名为 `design-taste-frontend`，许可为 MIT。[仓库](https://github.com/Leonxlnx/taste-skill) · [API](https://api.github.com/repos/Leonxlnx/taste-skill) |
| Impeccable · 119,946 | 对具体页面做 critique 或 audit，按优先级修改信息层级、排版和响应式表现。项目说明列出 Apache 2.0 许可。[仓库](https://github.com/pbakaus/impeccable) · [API](https://api.github.com/repos/pbakaus/impeccable) |
| Emil Kowalski Skills · 61,616 | 用 `animate` 推敲单一动作，用 `choreograph` 安排多个元素的先后，用 `improve-animations` 检查已有动效。仓库标注 MIT。[作者仓库](https://github.com/emilkowalski/skills) · [API](https://api.github.com/repos/emilkowalski/skills) |
| Remotion Agent Skills · 约 8.5k | 由框架团队维护。适合按帧组织动态排版、字幕与渲染。框架的运行条件按项目实际使用方式核对。[官方技能库](https://github.com/remotion-dev/skills) |

## 按媒介查规范

为品牌与编辑类项目找视觉方向，也可以看 [Pentagram 的 MIT Media Lab 项目](https://www.pentagram.com/work/mit-media-lab)、[Awwwards 网站案例](https://www.awwwards.com/websites/) 与 [Typewolf 字体实用案例](https://www.typewolf.com/)。[视觉定向模块](modules/art-direction.md) 示范怎样把案例中的观察转成自己的构图和用字决定。

| 对应模块 | 规范与原始资料 |
|---|---|
| 网页、交互、体验评审 | 检查窄屏重排、文字对比度、状态消息以及模态框焦点。组件文档用作实现参考。[W3C 重排](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) · [W3C 对比度](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) · [W3C 状态消息](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) · [Radix Dialog](https://www.radix-ui.com/primitives/docs/components/dialog) |
| 手机 App | 按平台决定导航、控件大小和辅助操作，再在目标设备上验证。[Apple 设计提示](https://developer.apple.com/design/tips/) · [Apple 辅助功能](https://developer.apple.com/design/human-interface-guidelines/accessibility) · [Android 辅助功能](https://developer.android.com/guide/topics/ui/accessibility/apps) |
| 游戏界面 | 设计 HUD 可读性、菜单返回路径、键盘与手柄焦点图。[Xbox 游戏无障碍指南](https://learn.microsoft.com/en-us/xbox/accessibility/guidelines) · [Godot 焦点导航](https://docs.godotengine.org/en/stable/tutorials/ui/gui_navigation.html) |
| 图像与视觉识别 | 查图像用途、替代文字和画面提示方法。制作中文封面或印刷物时，同时参考中文排版与供应商的印前设置。[W3C 图片决策树](https://www.w3.org/WAI/tutorials/images/decision-tree/) · [OpenAI 图像提示](https://developers.openai.com/api/docs/guides/image-prompting) · [W3C 中文排版需求](https://www.w3.org/TR/clreq/) · [Adobe 印前文件指南](https://helpx.adobe.com/indesign/desktop/print/print-production-and-file-creation/produce-print-ready-pdf-files.html) |
| 教学课件 | 图文对应、例题与新题交替、主动提取练习。用于选择教学活动并决定如何观察学习结果。[美国教育科学研究院实践指南](https://ies.ed.gov/ncee/wwc/PracticeGuide/1) |
| 视频与动态内容 | 检查字幕包含的信息、出现时机、镜头裁剪后的同步与导出。[W3C 字幕](https://www.w3.org/WAI/media/av/captions/) · [Remotion 字幕显示](https://www.remotion.dev/docs/captions/displaying) · [Remotion 字幕导出](https://www.remotion.dev/docs/captions/exporting) |
