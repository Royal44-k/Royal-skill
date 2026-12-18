# 模板适配契约

主规范规定消息名称，尚未固定全部载荷。本模板把以下载荷作为开发样例约定；正式平台如有不同，需同时改宿主和课件适配器，不能自称任意FLP宿主即插即用。

- iframe URL 查询：`hostOrigin`、`launchId`。只含启动引导，不含学生身份或凭证。
- `course.hello` 窗口消息：`{protocol:'flp.course', type:'course.hello', launchId, supportedProtocolVersions:['0.1']}`。
- `host.init` 窗口消息：`{protocol, protocolVersion:'0.1', type:'host.init', launchId, payload:{sessionId, attemptId, capabilities:['checkpoint','evidence'], restore:{revision,stateSchemaVersion:'1',state,progress}}}`；移交一个 MessagePort。
- 普通请求：`{protocol,protocolVersion,sessionId,requestId,type,payload}`。回应：`{protocol,protocolVersion,sessionId,replyTo,ok,data|error}`。
- `course.ready` payload：`{revision,stateSchemaVersion:'1',modelIds:[]}`。这个模板无AI，不报告虚假模型。
- host.start/pause/resume 请求：课件回成功确认。host.prepareExit：停止操作；若有在途或未确认保存，先等待/用原请求重试确认；然后提交一份新的最终快照，确认成功后再发course.exitReady `{exitRequestId,revision}`。重放旧保存的ACK不能代替本次退出的最终快照。
- checkpoint.save 及成功回应遵从主规范。开发宿主把state/progress/events合成一个localStorage值，演示持久化确认；它不具备账号、数据库事务、审核发布或生产隔离验收能力。

模板只有传感计数/参数操作，明确标为“协议练习，非AI课件”。开发宿主独立于课件包，不能一起作为课件上传。正式课件应实现真实AI、图形化编程、完整学习过程及人工审核。
