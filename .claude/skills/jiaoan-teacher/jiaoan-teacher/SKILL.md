---
name: jiaoan-teacher
description: 当用户需要将 Markdown 教学内容生成精美的 HTML 教案时使用。触发：生成教案、制作课件、把内容做成HTML页面、创建课程讲义、教学材料可视化。也用于 deepagents-learning 中各阶段的教案生成。
---

<what-to-do>

## 执行流程

收到教案生成请求后，按以下步骤执行：

### 1. 确定参数

向用户确认（若信息不全则提问）：
- **阶段编号**：对应 deepagents 课程 1-6 阶段，或其他课程阶段标识
- **教案标题**：如「阶段 2：理解基础智能体」
- **内容来源**：已有 Q&A 数据？还是需要 Agent 现场生成？

### 2. 收集/生成内容

若需 Agent 生成内容：
- 使用 `create_deep_agent` + 用户的 DeepSeek 模型配置
- system_prompt 设为「你是一个 AI 架构讲师，善于用类比和生活化语言解释技术概念。用 Markdown 格式作答」
- 逐条提问，收集 Markdown 格式的回答

### 3. 调用前端设计

**REQUIRED SUB-SKILL:** 使用 `ui-ux-pro-max` skill 获取设计建议：
- 配色方案（深色主题优先，匹配学习环境）
- 字体搭配（中文友好）
- 卡片布局参数
- 交互动效建议

### 4. 生成 HTML

参考 `template.html`（本 skill 同级文件），将以下内容填入模板：
- 教案标题
- 阶段编号
- 问题列表（图标 + 标题 + Markdown 正文）
- 页脚总结

HTML 要求：
- 单文件自包含
- 使用 `marked.js` CDN 做 Markdown 渲染
- 深色主题，与 deepagents-course.html 风格一致
- 响应式布局
- 所有 Markdown 内容存入 JS 变量，页面加载时渲染

### 5. 保存文件

- 目标路径：`lessons/phase-{N}/{slug}.html`
- 若目录不存在，先 `mkdir -p`
- 文件名用英文 slug（如 `create-deep-agent.html`）
- 用 `Write` 工具写入

### 6. 反馈

告知用户文件路径，并提醒可在浏览器中打开。

</what-to-do>

<supporting-info>

## HTML 模板规范

参见同级文件 `template.html`。核心要素：

| 组件 | 标签/选择器 | 说明 |
|------|------------|------|
| 页面标题 | `h1.page-title` | 渐变色文字 |
| 副标题 | `.subtitle` | 灰色说明文字 |
| 内容容器 | `#root` | JS 动态渲染区 |
| 卡片 | `.answer-card` | 每张卡片一段内容 |
| 卡片标题 | `.card-title` | 图标 + 标题 |
| Markdown 正文 | `.md-body` | marked.js 渲染 |
| 页脚 | `.footer` | 阶段总结 |

## 设计令牌

```css
--bg: #0f172a;      /* 主背景 */
--card: #1e293b;    /* 卡片背景 */
--text: #e2e8f0;    /* 正文色 */
--muted: #94a3b8;   /* 辅助文字 */
--accent: #38bdf8;  /* 强调色 */
--code-bg: #0d1117; /* 代码背景 */
--yellow: #fbbf24;  /* 加粗高亮 */
```

## 常见问题

| 问题 | 解决 |
|------|------|
| Markdown 未渲染 | 确认 `<script src="marked.js CDN">` 存在且网络可达 |
| 中文乱码 | 确保 `<meta charset="UTF-8">` 且文件以 UTF-8 保存 |
| 代码块样式丢失 | 检查 `pre code` 的 background 是否被覆盖 |
| Python 括号错误 | 字典嵌套链 `{"messages": [{"role": "user", "content": ...}]}` |

</supporting-info>
