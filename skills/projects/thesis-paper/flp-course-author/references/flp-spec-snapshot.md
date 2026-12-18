> 本地规范快照：2026-11-15；供教师制作时查阅，发布前与运行平台版本再次核对。

# FLP Course Package 与运行接口草案 0.1

日期：2026-11-15。状态：待实现的项目内规范，不是行业标准或兼容认证。本文为本目录字段与消息命名的主规范，研究稿中的候选字段以本文为准。MUST/必须表示拟定的接入要求，不表示已有校验器实现。

## 1. 合规对象与包边界

接收对象是构建完毕的静态 Web ZIP 包：根目录包含 UTF-8 的 `course.json`，课件的 HTML、JS、CSS、图片、模型、字体、Worker 和教学材料全部位于包内。不接收需平台执行 npm install、构建命令、安装钩子或服务器程序的源码工程。外部资料网址可在说明中列为参考，不得作为开课必需依赖。

```text
parcel-sort-1.0.0.zip
├── course.json
├── web/index.html
├── web/app.js
├── web/style.css
├── assets/cover.webp
├── assets/samples/...
├── models/...
├── resources/teacher.md
├── resources/worksheet.md
├── resources/rubric.md
├── resources/ai-disclosure.md
└── licenses/NOTICE.txt
```

除 `course.json` 外，目录名可以调整，按清单路径定位。首期包内路径统一 ASCII 字母、数字、`-_.` 和 `/`；中文用于页面标题和内容，不用于资源文件名。这是降低跨系统路径歧义的项目取舍。禁止空段、`.`/`..` 段、反斜线、绝对路径、URL、冒号、查询串、锚点、符号链接、重复条目及规范化重名。还需检查 Windows 保留文件名、末尾点和非法条目。

上传前作者可自检，上传后平台必须重新检查。未通过的原包留在隔离区，不产生学生目录资源。只有结构、运行、教学三层均通过，且有权限者批准，才允许发布。

## 2. 清单字段与逐文件清单

机器可读结构见 [course.schema.json](./course.schema.json)。填写示例见 [course.example.json](./course.example.json)。示例只有字段示范，摘要为零占位，不构成可上架包。

| 字段组 | 必填内容 | 约束 |
| --- | --- | --- |
| 身份 | schemaVersion、id、version | `draft0.1`；稳定课件 ID；初版内容版本限定 x.y.z |
| 展示 | title、summary、language、cover | 中文纯文本、zh-CN、本地图片；按文本转义渲染 |
| 教学 | audience、topics、durationMinutes、objectives、levels | 小学五六年级、初中入门或初中高年级；按实际学生基础选范围，课内三个层级分别有任务与目标 |
| 入口 | entry | 包内 HTML，相对路径，真实存在 |
| 协议 | protocol、supportedProtocolVersions | flp.course；初版仅 `["0.1"]` |
| 能力 | requiredCapabilities、optionalCapabilities | 必需 checkpoint、evidence；wasm 可声明；不能使用未授权能力 |
| 状态 | stateSchemaVersion | 课件内部状态格式版本，与内容版本和协议版本分开 |
| 离线 | offlineReady | 必须 true；还须断互联网、清缓存冷启动实测 |
| 教学资料 | resources | teacherGuide、worksheet、rubric、aiDisclosure 四种本地文件 |
| 来源 | license、assetSources | 课件许可、素材/模型/代码来源与使用依据，人工核对 |
| 文件 | assets | 除 course.json 外全部文件的 path、bytes、sha256、mediaType |

`id` 映射为平台的 `courseId`，不能凭自报 ID 修改其他作者的课件。上传人、权限、审核人、发布状态、包摘要、正式版本 ID 由平台生成并管理，不属于作者可自报事实。

每个文件在 assets 中恰好出现一次；所有声明的入口、封面、教学材料和许可文件必须位于 assets 中。实际解压文件集合必须与 assets 一致，不接受未列出脚本。course.json 不列入自身摘要，避免循环依赖；原始 ZIP 的 packageSha256 由平台对实际接收字节计算，并将该精确包与校验/审核报告绑定。逐文件摘要只能验证一致性，不能证明作者可信或内容无害。

教学层级集合须恰好含 basic、intermediate、advanced 各一项。对象唯一、资源引用、能力是否冲突、文件集合相等、SHA-256 真实值和路径规范化属于语义校验。JSON 解析还须拒绝重复键。Schema 不负责这些跨字段与文件系统约束。[JSON Schema 2020-12](https://json-schema.org/draft/2020-12)

## 3. 教学接入 Profile：pipeline-ai-edu

首期平台面向流水线 AI 教育，按本 Profile 审核首批三案和新增正式课件。

- 明示学习目标、适用学段、预计课时及基础/进阶/高阶任务；高阶任务允许自主改变方案，并非简单加快速度。
- 提供可操作图形化程序或等价受限指令编辑；不把观看视频和回答选择题单独当作趣味实践课件。
- 学生可先预测、运行、观察后果、自选线索、解释、改一处、复测原件，再测新件；根据课件情境组织，不强求固定页面排版。
- AI 说明必须交代输入、预处理、算法或模型、实际输出、得分含义、限制和资源出处。若某段为规则或预设模拟须标明，不将它称为真实视觉推理。模型分数不未经校准就称为“正确概率”。
- 将真实类别、模型标签、规则去向、执行结果分开；真实类别可在教学环节适时揭示，但不得被推理函数直接读取作输出。
- 提供教案、任务单与评价量规。完成状态、运行准确率和学生理解分开记录，教师自测与真实试教分开标注。

这层合规须人工查看运行与材料，无法只靠 JSON 字段自动认定。用于验证容器的第四个极简协议包可以是技术测试资源，但不得混入学生正式课件目录并假称已满足完整教学 Profile。

## 4. 运行源、能力与接口权限

宿主和每个不可变课件版本使用独立 origin，课件只从自己的内容源读取包资源。iframe 建议跨源并设 `sandbox="allow-scripts allow-same-origin"`；不允许课件与宿主同源再使用这一组合。具体单机与校内部署见[运行隔离研究](./runtime-isolation.md)。不同路径不是隔离边界，Cookie 也不按端口隔离。[MDN 同源策略](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Same-origin_policy)

初版只开放必要脚本、必要本地资源和获准的 WASM。课件不得使用外部必需服务、相机、麦克风、任意文件系统、宿主认证信息、顶层导航、弹窗或其他课件数据。正式保存只走宿主桥，不把学生资料留在内容源 localStorage/IndexedDB/Cookie。后一点属于作者规范与走查约束：allow-same-origin 并未强制关闭课件自己的存储 API，内容端口之间仍可能处于同一 Cookie 范围，不能宣传为浏览器已经完全禁止写入。

初版未发布资源仅由教师机/服务器本机的 loopback 静态服务提供预览，不向学生局域网开放该监听器；远程审核先不支持。本机浏览器直接访问预览静态资源仍可能绕过宿主界面，因此“授权预览”约束的是平台启动与记录，不是文件加密。已发布静态内容可被校内直接访问，包内不能含密钥、真实学生资料或依赖保密性的考试答案。两类服务的监听地址与可达性须实测；局域网发布不能误将隔离暂存目录一并暴露。

平台下发 CSP，禁止 JS unsafe-eval 和未经策略许可的内联脚本；图形化程序采用 JSON/AST 解释器。需要 WASM 时单独核对 wasm-unsafe-eval。不要把禁止任意求值与禁止所有算法混为一谈。[MDN script-src](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/script-src)

首期接收本人及授权教师制作的包。静态扫描、人工检查、iframe 和 CSP 均不能证明任意恶意代码安全，也不能构成 CPU/内存的系统级隔离；不将本方案宣传为开放任意作者的公开代码市场。

## 5. 握手与生命周期

1. 宿主先验证启动模式。student 模式只启动已发布且未封禁版本；preview 模式只允许授权人员启动静态检查已通过的精确不可变修订，数据写独立预览空间，不产生学生记录。两种模式使用相同的隔离和运行检查。宿主创建相应 attempt，确定内容 origin，生成随机 launchId，将期望宿主 origin 和 launchId 作为启动引导信息交给课件；不在 URL 传认证 token 或学生身份资料。
2. 课件安装监听器后发送 `course.hello`：协议、支持版本、launchId。
3. 宿主同时核对 `event.source === iframe.contentWindow`、精确 `event.origin`、launchId、格式和当前加载记录；选定协议与能力。
4. 宿主以 `host.init` 向精确 origin 转交 MessagePort，附 sessionId、attemptId、版本身份、授权能力、恢复信息和当前限额。课件同样核对宿主 origin/source/launchId，只接受一次初始化。
5. 课件完成资源、模型与状态恢复，发送 `course.ready`；宿主验证后发 `host.start`，再开放操作。
6. 运行控制使用独占 MessagePort。重载或关闭立即作废旧 session 和端口。端口消息没有窗口来源校验语义，须靠已建立的通道与逐条结构、会话、能力校验。

初始 postMessage 不使用通配 targetOrigin；load 事件不能替代 course.ready。[MDN postMessage](https://developer.mozilla.org/en-US/docs/Web/API/Window/postMessage)、[MDN MessageChannel](https://developer.mozilla.org/en-US/docs/Web/API/MessageChannel)

生命周期为 CREATED → HANDSHAKING → INITIALIZING → READY → RUNNING ↔ PAUSED → EXITING → CLOSED。异常停机标 FAILED，不转换为完成；完成是学习记录状态，可在退出前已完成或未完成。

## 6. 业务消息与回应

请求公共字段：protocol、protocolVersion、sessionId、requestId、type、payload。响应公共字段：protocol、protocolVersion、sessionId、replyTo、ok，以及成功的 data 或失败的 error。requestId 在一次保存重试中保持不变；有回应的控制请求同样用它防重复执行。消息仅接受 JSON 可表达值，不接受函数、DOM、循环对象或任意二进制；接收后对字段白名单验证，不动态执行 payload。

| 类型 | 方向 | 必须完成的行为 |
| --- | --- | --- |
| course.loading | 课件→宿主 | 显示真实加载阶段；可合并更新，不逐动画帧发送 |
| course.ready | 课件→宿主 | 报告已恢复 revision、状态版本、实际模型/资源身份 |
| host.start | 宿主→课件 | 幂等启动，不因重试生成重复工件 |
| state.load | 课件→宿主 | 只读取当前 attempt 最近提交状态，不能指定其他学生 |
| checkpoint.save | 课件→宿主 | 一次事务保存 state＋progress＋events，提交后回应 |
| host.pause / host.resume | 宿主→课件 | 确认暂停/继续；暂停失败时不伪装已经冻结 |
| course.complete | 课件→宿主 | 携已保存 revision 与证据ID；宿主查证据存在，再记“课件自报完成” |
| host.prepareExit | 宿主→课件 | 停止新操作并请求最终保存 |
| course.exitReady | 课件→宿主 | 关联退出 requestId 与最后已提交 revision；宿主核对后关闭 |
| runtime.error | 双向 | 错误码、阶段、是否可重试、可理解说明；不泄漏秘密和全路径 |

保存请求示例：

```json
{
  "protocol": "flp.course",
  "protocolVersion": "0.1",
  "sessionId": "session-demo",
  "requestId": "save-demo-01",
  "type": "checkpoint.save",
  "payload": {
    "stateSchemaVersion": "1",
    "baseRevision": 7,
    "state": {"taskId": "route-02", "program": [], "itemIds": ["sample-012"], "seed": 21},
    "progress": {"level": "intermediate", "completedTaskIds": ["observe-01"]},
    "events": []
  }
}
```

成功响应示例：

```json
{
  "protocol": "flp.course",
  "protocolVersion": "0.1",
  "sessionId": "session-demo",
  "replyTo": "save-demo-01",
  "ok": true,
  "data": {"revision": 8, "savedAt": "2026-11-15T06:00:00Z"}
}
```

示例 ID、时间、内容仅为协议说明，没有对应真实学生或保存操作。正式消息各 type 的独立 Schema 与 SDK 属于下一阶段实现内容；本次仅交付 manifest Schema，不声称已经实现消息校验器。

## 7. 保存、证据与退出一致性

宿主以当前会话绑定 attempt 和课件版本，忽略/拒绝任何越权指定其他对象的字段。state 是课件内部 JSON 快照；至少能恢复程序、参数、当前任务、样本 ID/种子及必要模拟状态。首期仅支持包内样本，以及可序列化的样本选择、标签、特征、k 值、阈值和可确定重建的模型配置；图像与基础模型以包内 ID 引用。学生新增图片、不可确定重建的训练权重先不开放，待附件保存与恢复能力单独设计验证后加入。

课件必须在模拟事件边界生成同一时刻的 state、progress、events 快照；异步识别回调应排入事件队列，在已提交事件之后或之前明确落位。一个 attempt 每次仅允许一个在途保存；payload 一经发送不可变，重试使用原副本。收到 ACK 后仅清除该批已确认事件，随后发生的新事件仍保留待存。正常退出先等待在途推理完成，或明确取消该推理并记录取消，再生成最终快照；不能把半完成的识别结果冒充可恢复状态。

保存流程：校验→检查幂等记录→比对 baseRevision→事务写 state/progress/events→记录新的 revision 与幂等结果→提交→回应。相同 requestId、相同内容重试返回原结果；相同 requestId、不同内容返回 REQUEST_ID_REUSED。baseRevision 过期返回 REVISION_CONFLICT，不静默覆盖另一个窗口的作品。事件以 `(attemptId,eventId)` 去重；同 ID 内容不同须拒绝。

证据事件建议字段：eventId、sequence、eventType、taskId、itemId、runId、payload。sequence 在 session 内递增，跨会话由宿主接收序列组织；时间戳不能当唯一键。关键事件为 prediction.made、run.finished、clue.opened、explanation.submitted、parameter.changed、retest.finished、transfer.finished。复测记录显式关联 priorRunId 和同一个 itemId；新件验证用不同 itemId，才能区分改对原件与迁移到新件。具体算法观察值放 payload，由课件事件词典说明。

course.complete 只能报告已提交 revision 对应的状态和证据；不传可信总成绩。没有保存成功的完成消息拒绝或要求先保存。教师评价另存。

正常退出：host.prepareExit→停止新操作→checkpoint.save→收到持久化成功→course.exitReady→宿主核对 revision→关闭。保存迟延或失败时显示最后成功点与重试入口；用户明确选择按上次存档退出后才能放弃未提交改动。崩溃/断电恢复到最近提交点，不能保证退出握手被执行。

## 8. 版本、限额和错误

版本身份包含 courseId、courseVersionId、version、packageSha256；已发布包不可改字节。相同 id/version 与相同摘要重复提交可幂等处理；不同摘要为 VERSION_CONFLICT，须新版本。新开课取目录默认版本，已有 attempt 固定旧版。首期不做状态自动迁移。紧急封禁优先于旧版续学，但保留作品与审计记录。

候选策略 policy-draft-01：ZIP 100 MiB、展开 300 MiB、3000 文件、单文件 100 MiB；普通消息 64 KiB/深度16；checkpoint 2 MiB、事件每批200条；握手5秒、初始化30秒、保存5秒后提示延迟、退出10秒后显示选项。数值只用于 PoC 起点，必须经三案体积和学校机器测试后调整。真实限额由上传页及 host.init 下发，不能把这些候选值当性能承诺。

解压按实际读出字节计量，控制条目、路径、耗时和容量；只看扩展名、压缩头或压缩比均不够。包有主动脚本，导入后不能在平台认证来源直接执行。[OWASP 文件上传指南](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)

错误码至少包含 MANIFEST_INVALID、PATH_INVALID、ASSET_MISSING、ASSET_HASH_MISMATCH、PROTOCOL_UNSUPPORTED、CAPABILITY_DENIED、SESSION_INVALID、MESSAGE_INVALID、REVISION_CONFLICT、REQUEST_ID_REUSED、QUOTA_EXCEEDED、MODEL_LOAD_FAILED、SAVE_FAILED、TIMEOUT、VERSION_CONFLICT。诊断提供阶段、字段/文件、可修复建议；面向学生的文案另写，避免把技术堆栈直接显示给儿童。

## 9. 上架判据与未完成事项

一份包能上架，需要：实际 ZIP 展开合规；清单与文件验证通过；隔离模式下完成 hello/ready/start；修改后保存、退出、重新打开能恢复；暂停/异常/超时有明确处理；断互联网冷启动可用；三层任务和教学材料走查通过；AI 真正输入与输出可复核；有权限者针对该精确摘要批准。

对应测试详见[上架流程与验收建议](./publishing.md)。验证报告要保留包、平台、校验器、策略、浏览器与机器版本，以及预期/实际和失败证据。不能只保存“通过”截图。

本次交付为规范文本、manifest Schema 与示例；尚未编写生产平台、完整 SDK、运行消息 Schema、ZIP 校验器和自动预览测试器。设计文件的一致性检查不代表平台已实现，也不代表教学有效性验证。
