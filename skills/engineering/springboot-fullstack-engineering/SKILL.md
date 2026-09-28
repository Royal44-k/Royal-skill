---
name: springboot-fullstack-engineering
description: Use when analyzing, building, evolving, testing, or preparing releases for Spring Boot plus Vue or React applications with relational databases, user-owned records, health or habit tracking, dashboards, reminders, or AI tool calling; especially when taking a classroom CRUD project toward production.
---

# Spring Boot 全栈工程

把需求、业务不变量、代码证据与发布证据连起来。适用于模块化业务应用；不是默认微服务模板，也不把健康记录平台当成医疗诊断系统。

## 开始

1. 判断本次是解释、审查、实现还是发布。审查不顺带改代码；实现请求内正常推进，只在缺失重要选择、越出授权或不可逆操作前确认。
2. 读取仓库约定与工作区状态；锁定 commit、构建文件、lockfile、配置、SQL、入口与现有测试。区分「代码事实」「推断风险」「目标设计」「已运行验证」。
3. 可运行只读盘点：`python scripts/inspect_project.py /absolute/repository/path`。它输出路径、行号和信号，不打印配置值，不运行仓库程序；不是漏洞扫描器，阴性结果不代表安全。
4. 对本次改动画一条真实调用链：页面 → 请求适配器 → 鉴权 → Controller → Service → SQL/外部服务 → UI 刷新。检查 Axios、原生 fetch、SSE、定时任务是否绕开共同约定。

## 按任务加载

- 需求、架构、数据与端到端功能：读 [生命周期与设计](references/lifecycle.md)。
- 登录、健康数据、AI、批量修改：读 [安全与 AI 边界](references/security-ai.md)。
- 构建、Vercel、数据库变更、运维：读 [发布与验证](references/release-verification.md)，同时检查安全与 AI 边界中的身份入口。
- 研究旧项目或选新版本：读 [源码案例与时效来源](references/case-and-sources.md)，现场核实版本，不复制案例版本号作为默认。
- 需要交付结构：按需使用 [工程工作单](assets/engineering-workpacket.md)；小改动仅填写相关部分。

## 执行要点

先写可观察的验收标准，再做最小纵向切片。保留现有合理实现，新增测试覆盖本次风险；不为“现代化”一次替换整个技术栈。

每个写操作明确：服务端身份、对象归属、输入单位/时区、事务范围、并发策略、重复请求行为。先查再写不是并发约束；普通事务不自动提供幂等。网络调用与长时间 AI 生成不要占住数据库事务。

涉及发布时，登录成功不是鉴权完成：还查注册/找回密码、关闭邮件后的行为、改密后的会话、双用户越权、生产配置及 SQL 是否夹带演示删除。AI 的提示词确认不等于服务端批准，聊天重试不等于操作可以重复执行。

涉及“最新/前沿/平台支持”时查官方当前资料，记录日期和版本。Spring Boot、JDK、MyBatis starter、Spring AI、Node/Vite 作为兼容组合验证；滚动文档不能倒推旧版能力。性能升级须有负载证据；微服务、RAG、MCP、虚拟线程按问题选择。

## 交付

给出结果、关键文件、运行过的命令与结果、未验证事项、回滚/恢复办法和下一步。没有运行的检查写「待执行」，不能把清单、静态审查或模拟测试描述为已上线成功。实施中发现与需求冲突的规则，记录决策，不悄悄改变语义。
