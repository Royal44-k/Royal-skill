---
name: design
description: 设计或精修网站、App、游戏界面、课件、宣传物料、视频和图像。按用户要交付的作品选取视觉定向、Claude 创作方法、交互精修或设计评审，并在需要可编辑画稿或动态媒体时匹配 Figma、Canva、Runway 等制作工具。
---

# Design · 审美设计技能包

用户点名模块时直接读对应文件。定位具体问题时先判断它发生在什么载体、哪一个动作或哪一次观看中，再挑最贴近的模块。只审一处弹窗时，直接进「交互细节」即可。制作整套作品时，可以用一个媒介模块配一个专项模块。

先认清用户要接收的东西：**审稿意见、可以继续改的源稿、可以操作的界面，还是已经导出的成品**。已有作品先看原件，保留指定的内容和编辑边界。制作任务一直做到相应文件可打开或关键路径可操作。涉及本地素材、零预算或指定软件时，据此选择制作路径。

用户说「更高级」「更有设计感」时，先取项目里一个真实局部定位问题。能从现稿看出标题抢过主体、字距割裂词组或图片裁掉动作，就直接做可比的小改稿。若有两个合理方向，用同一份文案和素材比较，把决定记在本项目里。[视觉定向](modules/art-direction.md) · [精修与复验](modules/design-critique.md)

| 想完成的工作 | 读取 | 从哪里开始 |
|---|---|---|
| 定风格、看参考、比较美术方向 | [视觉定向](modules/art-direction.md) | 用同一份内容比较不同的阅读顺序与视觉主角 |
| 网站、内容页、工作台、响应式前端 | [网页界面](modules/web-ui.md) | 先确定访客来读、来选还是来操作 |
| iOS 或 Android 应用 | [移动应用](modules/mobile-app.md) | 从拇指、软键盘和返回路径检查真实屏幕 |
| 弹层、输入、动效、反馈、错误恢复 | [交互细节](modules/interaction.md) | 写清动作前后、等待中和失败时看到什么 |
| 多页面字阶、配色、组件状态与一致性 | [设计系统](modules/design-system.md) | 用真实控件检验共用规则，再扩展到各端 |
| 游戏 HUD、菜单、叙事选择 | [游戏界面](modules/game-ui.md) | 分配玩家操作时与暂停时的注意力 |
| 教学课件、讲解、练习和投影 | [课件](modules/courseware.md) | 把一个学习目标落实成可观察的学习动作 |
| 品牌主视觉、海报、中文断行、印刷 | [视觉识别与平面](modules/visual-identity.md) | 在最终裁幅试排长标题，多语言排版细节可查设计系统的中文试样 |
| 图片生成、产品图、封面和系列插画 | [图像指导](modules/image-direction.md) | 指定画面用途、主体和构图，在目标裁幅验图 |
| 短片、演示视频、分镜与字幕 | [视频](modules/video.md) | 把观众该看懂的变化写成可剪辑的镜头 |
| 已有作品诊断、方案比较、交付前复查 | [设计评审](modules/design-critique.md) | 指出具体位置、影响、修改手段及复验条件 |
| 借鉴 Claude 的审美方法、系列主题、生成纹样或原型比较 | [Claude 创作方法](modules/claude-creative-methods.md) | 按要解决的视觉问题选方法，可离线对照官方原文 |
| 指定 Figma、Canva、Runway，或需要交接可编辑文件与成片 | [制作工具选择](modules/design-tools.md) | 先确定接手者要改什么，再选对应平台、工具和交付格式 |

## 在任务里怎么用

- **从零制作。** 取用户已有内容、受众、主要动作和交付尺寸作为起点。若关键资料暂缺，先用明确标出的假设做可替换部分。按要求交付可操作前端、可编辑文件或成品媒体。调用现有制作工具时沿用项目栈和品牌素材。
- **优化一个细节。** 先复现问题。例如用户说手机结算页面“很乱”，打开软键盘实际试填，辨认是顺序、遮挡还是错误提示的问题。保留有效的布局，只改能解释问题的部分。
- **跨媒介延展。** 先选哪个版本承载完整内容，再决定其他版本各保留哪项识别特征。例如宣传海报保留展名与日期，视频首镜保留主视觉的拍摄角度，报名页保留与行动直接相关的信息。
- **验收。** 采用所选模块的走查办法，对照当前产物给出证据，如移动端截图、手柄焦点路径、打印样张或视频时间码。分清实测结果与待设备、印厂或读者确认的部分。

交付时把最适合用户先打开的文件或页面放在前面。若要求能继续修改，实际检查一次指定元素能否独立替换或改字；若要求成片或可运行界面，在导出文件或实际页面上完成对应检查。用户已经选定方向时，把选择理由沿用到同项目下一件作品，由第二个尺寸或状态验证它是否仍成立。

## 按需调用 Claude 官方原文

包内收录了 Anthropic 两个官方仓库的技能说明。想探索网页风格、海报构图、生成艺术、主题与品牌，可以先读[中文创作方法](modules/claude-creative-methods.md)，再按需打开[六份创作技能原文](upstream/anthropic-creative/SNAPSHOT.md)。想研究、评审、改文案或交付组件时，从下面七份产品设计原文选择。用户可直接说「用 Design 里的 Claude UX Copy 改这个确认框」。

| 任务 | 可离线读取的上游技能 |
|---|---|
| 定义调研问题、访谈计划；归纳已有观察 | [User Research](upstream/anthropic/design/skills/user-research/ORIGINAL.md) · [Research Synthesis](upstream/anthropic/design/skills/research-synthesis/ORIGINAL.md) |
| 评审可用性、视觉层级或无障碍 | [Design Critique](upstream/anthropic/design/skills/design-critique/ORIGINAL.md) · [Accessibility Review](upstream/anthropic/design/skills/accessibility-review/ORIGINAL.md) |
| 改按钮、空状态、确认框或错误提示 | [UX Copy](upstream/anthropic/design/skills/ux-copy/ORIGINAL.md) |
| 建立组件规范、交付开发所需的状态与行为 | [Design System](upstream/anthropic/design/skills/design-system/ORIGINAL.md) · [Design Handoff](upstream/anthropic/design/skills/design-handoff/ORIGINAL.md)。交付给用户的规格可直接保存在项目中；在外部系统建工单或发送给同事按用户的具体委托执行。 |

## 调用示例

- `$design 使用移动应用和交互细节模块，优化报名表在软键盘弹出、校验失败和返回修改时的体验。`
- `$design 用游戏界面和课件模块，把潮汐曲线做成一关可以预测、选择并得到反馈的教学小游戏。`
- `$design 用视觉定向和图像指导，为社区旧物展做两种跨海报与竖屏封面的构图，使用相同的展名和实物照片。`
- `$design 只用设计评审模块，看这张首页截图。逐条区分画面能证明的现象与需要操作网页才能验证的问题。`
- `$design 用 Claude 的主题与构图方法做戏剧节主视觉，分别说明 Canva 海报中哪些元素能编辑，Runway 镜头里哪些特征要保持一致。先给两张构图小样。`

完整出处见[来源目录](SOURCES.md)。平台条件见[连接与额度](CONNECTORS.md)。评估这套技能本身时，用[固定题与实测记录](EVALS.md)比较同一简报的成品。模块可以离线读取。
