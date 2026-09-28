# IoT 能力、数据口径与安全动作

## 先做能力表，再画控制按钮

每台设备记录型号/固件、传感器、执行器、测量单位、误差、采样频率、上报延迟、在线/离线能力、识别宠物方式、限制、数据和接口权限。厂家宣传、实验室实测、家庭实测分别列证据。

| 设备 | 可观测 | 可执行 | 常见不可推断 |
|---|---|---|---|
| 喂食器 | 料仓余量估计、出粮回执；有秤才可测相应重量 | 按能力定时/定量出粮 | 出粮量不等于吃下量，更不等于某只宠物摄入 |
| 饮水机 | 水位、泵状态；有流量/称重传感才有对应量 | 泵模式若硬件支持；人工补水记录 | 水量差含蒸发、泼洒、清洗、补水，不能直接当饮水 |
| 摄像头 | 视频/音频流及模型观测 | 麦克风/扬声器/云台仅在支持时 | 抓挠、静止、离开画面不直接诊断情绪、睡眠或安全 |

PetLink mock 应清楚标“模拟设备/演示画面”。前端不直接伪造物理状态，以 gateway 统一返回可观察结果；真实接入增加服务端权限和设备回执，不只是替换 fetch URL。

## 推荐数据实体（按范围裁剪）

```ts
type DataQuality = 'valid' | 'missing' | 'stale' | 'suspect';
type IdentityBasis = 'unknown' | 'manual' | 'rfid' | 'vision';
type CommandState = 'pending' | 'success' | 'failure' | 'unknown';

interface Observation {
  id: string;
  householdId: string;
  deviceId: string;
  petId: string | null; // 未知就是 null，不能平均分摊
  metric: string;       // dispensed_mass_g，不偷换成 eaten_mass_g
  value: number | null;
  unit: string;
  measuredAt: string;   // ISO 8601，含时区/UTC
  receivedAt: string;
  quality: DataQuality;
  source: 'sensor' | 'manual' | 'derived' | 'mock';
  identityBasis: IdentityBasis;
  identityConfidence?: number;
  calibrationVersion?: string;
}

interface DeviceCommand {
  id: string; // 全局唯一，不只依赖 Date.now()
  idempotencyKey: string;
  householdId: string;
  deviceId: string;
  actorId: string;
  action: string;
  parameters: Record<string, unknown>;
  requestedAt: string;
  expiresAt: string;
  state: CommandState;
  reasonCode?: string;
  deviceAcknowledgedAt?: string;
  executedAt?: string;
}
```

再按需要增加 Pet、Device、CareEvent、CarePlan、Invitation、Product、CartItem、Order。宠物档案可以多设备关联；设备可以服务多宠。事件区分观测、命令、执行结果、人工确认、提醒处理与订单，不全塞进一条自由文本。保存原始证据、派生算法版本、操作者及关联命令，便于解释和纠错。

`DeviceStatus` 不建议把 warning 与 online/offline 混成单一互斥值：可用性 `online/offline/unknown` 与健康告警列表是两个维度。离线且余粮低可以同时存在；演示类型若保留三值，至少在 UI 显示两个维度的事实。

## 网关契约

```ts
interface DeviceGateway {
  readStatus(deviceId: string): Promise<DeviceSnapshot>;
  readEvents(input: { householdId: string; cursor?: string }): Promise<EventPage>;
  execute(input: ActionRequest): Promise<CommandReceipt>;
  readCommand(commandId: string): Promise<CommandReceipt>;
}
```

以上类型为设计契约示意，不是可直接编译的完整 SDK。原型的 `pending | success | failure` 可演示简化状态；真机必须能表达“结果未知/待核实”。可用订阅或轮询更新，记录过期与重连策略。服务端拒绝跨家庭对象访问、失效邀请、不支持动作、越界量、计划冲突、重复语义和过期命令；UI 禁用不能替代这些检查。

## 命令生命周期

```mermaid
flowchart TD
  A[用户选择加餐量] --> B[显示目标设备与当日记录并确认]
  B --> C{权限 输入 配额 在线状态校验}
  C -->|拒绝| D[说明原因 不发送]
  C -->|通过| E[生成幂等命令 pending]
  E --> F{设备执行回执}
  F -->|明确执行成功| G[success 记录实际出粮证据]
  F -->|明确未执行且失败| H[failure 检查后允许新命令]
  F -->|超时或链路中断| I[unknown 查询原命令 不盲目再喂]
  I --> J{重连后核对设备日志}
  J -->|已执行| G
  J -->|确认未执行且已过期| H
  J -->|无法确认| K[提示现场核实 保留未知]
```

“重试网络请求”沿用同一幂等键；“确认未执行后重新尝试动作”才创建新命令。设备端持久去重与截止时间同样重要；HTTP 200 或消息代理收到不是物理执行成功。传输的至少一次投递不保证物理动作仅一次。

测试快速双击、两个成员同时点击、刷新后再点、离线重连、云端超时但设备已执行、设备重启丢缓存、时钟偏移与计划加餐冲突。设备不能可靠确认时，产品应降级到人工核实，不以乐观动画隐藏风险。

### 未知动作的关闭条件与并发

幂等只解决同一逻辑命令的重复投递，不能防止两个成员用不同键重复加餐。服务端应按设备串行判断冲突动作，并将未决动作、已保存计划与当日照护额度一起纳入检查；设备端仍须执行安全边界。未知动作存在时，阻止冲突的新命令，不只锁住某个浏览器按钮。

| 可取得的证据 | 可以更新什么 | 仍不能做什么 |
|---|---|---|
| 仅 App 超时/HTTP 已接收 | 通信状态与 unknown | 不能判断物理失败，不再发送新加餐 |
| 与命令 ID 绑定的可靠执行记录 | 记录已执行及可证明的量 | 没有称重就不写实测克数，不推断哪只宠物吃了 |
| 现场看到盆里有粮/没粮 | 人工观察事件 | 不能确定本次动作是否执行或是否将迟到 |
| 设备证实未执行，且旧命令在设备端已过期/被可靠取消 | 可以关闭未知；主人重新判断照护需要 | 不自动补发，不仅凭云端标 expired 就解锁 |
| 现场检查结束但旧动作仍可能在途 | 完成检查任务，保留命令未知 | 不能把“已处理提醒”当“设备已恢复” |

解除冲突限制的证据、执行权限和审计人由具体设备协议与安全方案定义。硬件无法保证截止时间、持久去重或取消时，不能在生产中承诺安全重传；安排现场人员按厂家安全指引核查/隔离未决动作，并由主人决定后续照护。不要无限等待 App 结果而忽略宠物基本照护，也不要让照护人通过重复按物理出粮键试探。

最低接入问卷：原生单位/档位是什么？回执证明收件还是执行？有无实测量？日志可否按命令查询？过期与去重是否跨设备重启？计划如何版本化？人工物理按键是否入日志？没有答案就保留未知，不复用示例中的克数或百分比。

## 离线与本地计划

明确区分断网、断电、备用电源、电机故障、传感器故障。某型号能离线按已保存计划出粮不代表能远程加餐；恢复连接后过期命令不应集中补执行。配置版本、时区、夏令时、系统时间修正及跨日计划要有明确规则，不能重复执行一顿。

计划修改采用版本校验与设备确认；显示“待同步”而不是立即“已生效”。OTA 更新需签名、回滚与断电恢复策略，避免在关键执行阶段升级。物理安全保护独立于云服务、用户浏览器和营销订阅。

## 趋势与 AI：分三层

1. **原始观测**：如水位变化、泵活动、秤读数。区分采集时间、收到时间与有效覆盖。
2. **解释性摘要**：比较相同口径和时间段，明确缺失、基线窗口、单位、异常剔除方法。
3. **推断/建议**：先排除设备与环境因素，只给与证据一致的非诊断下一步。

7 日均值必须说明参与天数；缺失不是 0，低覆盖不插值成确定健康结论。未校准传感器不显示不合理小数。群体阈值不能直接替代个体基线；湿粮切换、换设备、清洗、出游等要标注干扰。

视觉识别要有置信度校准、混淆矩阵、不同光照/品种/多宠遮挡验证和未知类别；无法区分时保持家庭级。LLM 摘要只使用有出处的结构化事实，不决定机械动作、疾病风险或处方。若用生成模型，校验模型输出、保留依据、禁止编造缺失读数。

## 存储、隐私与可测试性

演示：版本化 localStorage，迁移/损坏恢复、reset 仅清本项目键，不清浏览器其他数据。可注入延迟、失败、离线、无数据，用固定种子或测试时钟保证可复现。

生产：设备注册与轮换、每家庭隔离、传输/存储保护、最小保留、访问审计、可撤销流凭证、签名更新、漏洞与停服流程。视频签名链接不要出现在公开日志或分析事件中。运营指标只采所需元数据，不把家庭视频上传给通用埋点系统。
