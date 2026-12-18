# 全屏体验与协议边界

用户已明确要求课件全屏。首选平台运行栏提供“全屏体验/退出全屏”：在宿主按钮点击处理器里对包含课件 iframe 与必要控制栏的容器调用 `requestFullscreen()`，监听 `fullscreenchange` 更新按钮；退出用 `document.exitFullscreen()`，保留 Esc 退出方式。浏览器不支持或拒绝时提示并使用页面内宽屏布局，不谎报已进入浏览器全屏。

本技能的开发宿主有真实按钮示例。课件本身响应 iframe 尺寸，不触发顶层导航，也不为了全屏开放所有 sandbox 权限。

FLP 0.1 主规范没有定义课件→宿主的全屏请求类型。模板不擅自加必需能力。后续可以协商可选 `ui.fullscreenPrompt`：课件请求宿主显示全屏按钮，用户在宿主再点击进入。异步 postMessage 不保证把瞬时用户激活转交给宿主，不设计“收到消息必定立即全屏”的假协议。

若以后允许 iframe 自己调用全屏，宿主还需明确 Permissions Policy/iframe allow；与顶层宿主容器全屏是两条不同路径。初版按宿主按钮实现，测试不支持、拒绝、Esc 退出和状态恢复。

技术依据（2026-11-15读取）：[MDN requestFullscreen](https://developer.mozilla.org/en-US/docs/Web/API/Element/requestFullscreen)、[MDN postMessage](https://developer.mozilla.org/en-US/docs/Web/API/Window/postMessage)。代码示例不代表所有浏览器均支持。
