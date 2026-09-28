# 案例与时效来源

核查日：2026-09-18。案例：[health-life-system](https://gitee.com/Yurinanami/health-life-system)，Git SHA `8df7b8dcba6023c5b118205881881715631a1f20`。以下是该commit静态观察，不应投射为所有SpringBoot项目都有的缺陷；未运行该应用。

## 优先检索路径

- `backend/pom.xml`：Boot3.5.4、Java17、MyBatis starter3.0.3、Spring AI1.1.7，Web MVC。
- `frontend/package.json`与lockfile：Vue3、Vite8、TS6、Pinia、Tailwind4；依赖范围与锁定解析版本分开。
- `backend/.../service/auth/AuthService.java`：mail关闭接受固定验证码；普通SHA256；改密未见撤销旧session调用。
- `backend/.../interceptor/LoginPermissionInterceptor.java`：服务端角色检查，仅afterCompletion清理ThreadLocal，异步开始线程清理仍需补充；同时接受URL session参数。实际包位置以文件检索为准。
- `frontend/src/api/http.ts`及`modules/ai/api.ts`、`modules/nutrition/api.ts`：Axios与两条原生流式fetch，单改baseURL不全。
- `service/exercise/ExerciseService.java`及Mapper：已有对象归属校验，不应误报完全无权限；先查再插，DDL仅普通索引，业务重复约束未由DB兜底。
- `service/ai/AiChatService.java`与`AiToolSupport.java`：服务端ToolContext传身份是可保留的设计。工具删除确认主要在提示词/注解描述，执行需要独立批准策略。
- `service/nutrition/NutritionAdviceService.java`：同步@Transactional路径包住AI远程调用；流式完成落库需另验取消/失败路径。
- `database/modules/07-sleep-record.sql`含针对用户1/2的演示DELETE，生产不能照搬。`database/README.md`列到12，但存在13-ai-chat.sql。
- `service/reminder/ReminderEmailScheduler.java`使用内存去重，重启/多实例/缩容不保证可靠提醒。
- `.workflow/health-life-release.yml`为Gitee，跳过后端测试并在构建时改CORS；不是GitHubActions。

## 官方资料入口

使用时重新打开，核实版本/维护状态/变更日期；断网时标记未核实，不把下面的日期当长期承诺。

1. [Spring Boot maintained versions](https://github.com/spring-projects/spring-boot/wiki/)；[4.0 migration](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide)：旧项目先最新可用3.5补丁作为迁移站，再按starter兼容迁4.x；不把3.5.4当新项目默认。
2. [MyBatis starter兼容表](https://mybatis.org/spring-boot-starter/mybatis-spring-boot-autoconfigure/)；[Spring AI upgrade](https://docs.spring.io/spring-ai/reference/upgrade-notes.html)：BOM与示例按版本配套。
3. [Modulith验证](https://docs.spring.io/spring-modulith/reference/verification.html)：模块边界可自动检查，不等于已经拆微服务。
4. [Vue工程化TypeScript](https://vuejs.org/guide/typescript/overview.html)；[Vite环境变量](https://vite.dev/guide/env-and-mode)：VITE变量会进入客户端产物。
5. [MySQL事务](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-model.html)；[Flyway migrations](https://documentation.red-gate.com/flyway/flyway-concepts/migrations)：事务/版本迁移以实际DB版本核实。
6. [Spring Security密码存储](https://docs.spring.io/spring-security/reference/features/authentication/password-storage.html)；[CSRF](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html)；[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)；[BOLA](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/)。
7. [Spring AI工具调用](https://docs.spring.io/spring-ai/reference/api/tools.html)；[OWASP提示注入](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)：模型提示与服务端授权分离。
8. [Vercel Container Images](https://vercel.com/docs/functions/container-images)；[rewrites](https://vercel.com/docs/rewrites)；[Vite部署](https://vercel.com/docs/frameworks/frontend/vite)：2026-09所见容器支持处Beta，是否适合本项目尚需PoC。
9. [Testcontainers](https://java.testcontainers.org/modules/databases/mysql/)；[Playwright实践](https://playwright.dev/docs/best-practices)；[WCAG2.2](https://www.w3.org/TR/WCAG22/)。
10. [OpenTelemetry概念](https://opentelemetry.io/docs/concepts/)；[SRE的SLO](https://sre.google/workbook/implementing-slos/)；[NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final)。

这些链接是继续研究入口；采用依赖前还需核对实际版本的发布说明、支持窗口、许可证和回归结果。
