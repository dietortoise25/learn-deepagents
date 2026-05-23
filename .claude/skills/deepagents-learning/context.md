# 学习上下文

## 🎯 终极项目

**「费曼学习 · Deep Agents」** — 学习之旅的终极产出。一个帮助用户用费曼技巧理解 AI 概念的全栈智能体应用。

- **前端**：Web UI 对话界面 + 知识卡片 + 学习进度可视化
- **后端**：deepagents 驱动的费曼讲师 Agent
- **部署**：前后端一体化
- **核心能力**：教案生成、概念拆解（类比+代码+图示三线程）、自动测验、进度持久化

6 个阶段各贡献一块拼图，最终拼成完整项目。

## 学习者档案

| 维度 | 详情 |
|------|------|
| **编程背景** | 强 JS/前端，弱 Python |
| **操作系统** | Windows 11 + Git Bash (MINGW64) |
| **密钥管理** | 偏好 `.env` 文件（来自 JS 项目习惯） |
| **API 架构** | 偏好 Anthropic 兼容接口 |
| **模型选择** | DeepSeek V4 Flash (`deepseek-v4-flash`) |
| **学习风格** | 结构化渐进式、需要进度追踪、喜欢类比和可视化解释 |
| **沟通习惯** | 中文优先、偏好选择题 + 开放选项 |
| **代码偏好** | 需要逐行注释解释、踩坑要立刻记录 |

## 环境快照

- **Python**: 3.12.0 (`C:\Users\Alan\AppData\Local\Programs\Python\Python312`)
- **虚拟环境**: `deepagents-env/`（项目根目录）
- **关键依赖**: deepagents 0.6.3, langchain 1.3.1, langchain-anthropic 1.4.3
- **pip 源**: 清华镜像 (`pypi.tuna.tsinghua.edu.cn`)

## 踩坑记录

### 2026-05-23 — 阶段 1：环境搭建

| # | 现象 | 根因 | 解决方案 |
|:---|------|------|----------|
| 1 | `pip install` 报 `Fatal error in launcher` | PATH 中的 pip 指向已卸载的 Python 3.13 | 始终用 `python -m pip` 替换裸 `pip` |
| 2 | `deepagents-env\Scripts\python.exe` 在 Git Bash 中报 `command not found` | Windows 反斜杠不被 Bash 识别 | Git Bash 下用 `./deepagents-env/Scripts/python.exe`（正斜杠） |
| 3 | `python -m venv deepagents-env` 报 `Permission denied` | 残留了上次创建失败的不完整 venv 目录 | `rm -rf deepagents-env` 后重建 |
| 4 | Agent 调用报 `anthropic.NotFoundError: 404` | `anthropic_api_url` 写了完整路径 `.../v1/messages`，SDK 自动追加后变成 `.../v1/messages/v1/messages` | `anthropic_api_url` 只写 base URL：`https://api.deepseek.com/anthropic` |
| 5 | Agent 返回结果 `print` 出来是列表而非字符串 | Anthropic 模型返回内容块列表 `[{"type":"thinking",...}, {"type":"text","text":"..."}]` | 提取 `text` 类型的块：`[b["text"] for b in content if b["type"]=="text"]` |

### 2026-05-23 — 阶段 3：write_todos 任务规划

| # | 现象 | 根因 | 解决方案 |
|:---|------|------|----------|
| 9 | write_todos 数据结构答错 | 把字典列表 `[{content, status}]` 和 JSON 字符串搞混 | write_todos 接收 Python 对象，每个任务由 `content` + `status` 两个字段组成 |
| 10 | 教案只有演示没有代码讲解 | 提问列表缺少代码展示题 | jiaoan-teacher skill 已更新：每份教案强制至少一段核心代码+逐行注释 |
| 11 | Agent 只说「我来写文件」但不真正调用 write_file | system_prompt 太软，Agent 选择偷懒描述而非执行 | prompt 必须明示 ❌错误示例 / ✅正确示例，强制要求特定场景必须调工具 |
| 12 | `glob("**/*.md")` 报 `ValueError: '**' can only be an entire path component` | deepagents 0.6.3 的 FilesystemBackend.glob 对 `**` 嵌套模式有 bug | 用简单模式如 `*.md`，或 `ls` 代替递归搜索 |
| 13 | Agent 把文件写到 `/home/`、`/tmp/` 等位置而非 `agent-workspace/` | `virtual_mode=False`（默认）允许 Agent 访问全文件系统 | 设置 `FilesystemBackend(root_dir="...", virtual_mode=True)` 强制沙盒 |

### 经验法则

- **工具调用 101**：system_prompt 必须写「你必须真正调用工具，而不是描述你会怎么做」，并给出正反例。AI 天生是语言模型，不说清楚它会倾向「描述」而非「执行」。

### 反馈记录

| 日期 | 反馈 | 行动 |
|------|------|------|
| 2026-05-23 | Agent 长任务时终端无反馈，心慌 | 所有脚本改用流式模式 + 旋转动画 |
| 2026-05-23 | 教案缺少代码讲解 | jiaoan-teacher 强制要求每份教案含代码卡片 |

### 规避策略

- Windows + Git Bash 环境：路径统一用 `/`，Python 命令统一用 `python -m pip` / `./venv/Scripts/python`
- DeepSeek + Anthropic 兼容接口：`ChatAnthropic(anthropic_api_url="https://api.deepseek.com/anthropic")`（不要追加 `/v1/messages`）
- 所有 API 调用结果先 `print(type(content))` 确认格式再解析
- Python 字典嵌套：括号链 `}]})` 的对应关系 → `}` 关内层字典 `]` 关数组 `}` 关外层字典 `)` 关函数调用。少一层就 SyntaxError
- 生成 HTML 教案时，Markdown 原文不能直接塞 HTML，需要客户端渲染器（如 marked.js）或服务端转换

### 2026-05-23 — 阶段 2：理解基础智能体

| # | 现象 | 根因 | 解决方案 |
|:---|------|------|----------|
| 6 | `SyntaxError: closing parenthesis ']' does not match opening parenthesis '{'` | 字典嵌套括号链不对：`q["prompt"]]})` 少了一个 `}` 关内层字典 | 正确链条：`q["prompt"]}]})` |
| 7 | HTML 教案显示原始 Markdown（`###`、`**` 等） | 未做 Markdown→HTML 转换，Agent 产出的是 Markdown 文本 | 用 `marked.js` CDN 客户端渲染，或用 Python markdown 库服务端转换 |
| 8 | 测验选项暴露答案 | `AskUserQuestion` 的 `(推荐)` 标签会标注在选项后面 | 将所有选项写得同样有说服力，不使用推荐标签暴露答案 |

### 测验记录

| 日期 | 阶段 | 成绩 | 备注 |
|------|:---:|:---:|------|
| 2026-05-23 | 2 — 基础智能体 | 3/3 ✅ | 全对；指出 `(推荐)` 标签暴露答案 |
| 2026-05-23 | 3 — write_todos | 2/3 | Q2 数据结构答错，已讲解修复 |

---

## 2026-05-23 结课总结

### 学生学习表现 ⭐⭐⭐⭐☆

| 维度 | 评价 |
|------|------|
| **进度** | 完成阶段 1-3，阶段 4 代码已跑通。4/6 阶段 |
| **测验** | 均分 83%（5/6），概念理解扎实 |
| **主动性** | 极佳。主动设计费曼终极项目、要求测验防偷懒、指出教学问题 5 次 |
| **Python 成长** | 从 `pip` 报错不知所措 → 能独立识别 `SyntaxError` 并发现括号规律 |
| **最大亮点** | 提出「教案老师」skill 化思路、「班主任」角色命名、流式输出需求——这些都不是「学生问题」而是「产品思维」 |

### 教师自我反思

| # | 失误 | 影响 | 改进措施 |
|:---|------|------|----------|
| 1 | 同一括号错误在 3 个脚本中出现 | 学生连续被 `SyntaxError` 打断，浪费时间 | 建立 Python 字典嵌套自检清单：`}]})` |
| 2 | 生成 HTML 不带 Markdown 渲染器 | 第一版教案不可读 | jiaoan-teacher skill 强制 marked.js |
| 3 | 教案缺代码讲解 | 阶段 3 变成纯演示 | jiaoan-teacher 强制每份教案含代码卡片 |
| 4 | 未设置 `virtual_mode=True` | Agent 文件四处散落 | 阶段 4 脚本已修复，记录为踩坑 #13 |
| 5 | 使用 `**` glob 模式 | deepagents 0.6.3 的已知 bug 导致崩溃 | 记录为踩坑 #12 |
| 6 | 初始无流式输出 | 学生心慌，体验差 | 所有后续脚本加旋转动画 |
| 7 | 测验选项标记 `(推荐)` | 暴露正确答案 | 后续出题去掉标记 |
| 8 | 未先自测就让学生跑 | 每个脚本首次运行都报错 | **新规则：写完脚本必须自己验证语法后再交付** |

### 教案准确性审查（vs context7 官方文档）

经与 `context7` deepagents 官方仓库文档交叉比对：

| 审查项 | 结论 |
|--------|------|
| `create_deep_agent` 参数列表 | ✅ 正确。model/tools/system_prompt/subagents/backend 均与官方一致 |
| SubAgent TypedDict 字段 | ✅ 正确。name/description/system_prompt 为必填，其余可选 |
| `write_todos` 数据结构 | ✅ 正确。`[{content, status}]` |
| `FilesystemBackend` 用法 | ✅ 正确。`root_dir` + `virtual_mode` 均有效参数 |
| `agent.invoke()` 调用格式 | ⚠️ 我们用了 `{"messages": [{role, content}]}` 列表格式，官方示例是 `{"messages": "字符串"}` 简化格式。**两种都有效**，但应告知学生简写形式存在 |

> **需向学生补充**：`agent.invoke({"messages": "你的问题"})` 直接传字符串也可以，langchain 会自动包装为正确的消息格式。我们一直用的列表格式更显式，但写简单脚本时简写更方便。

### 明天继续

- 验证阶段 4 `virtual_mode=True` 修复后文件是否正确生成
- 完成阶段 4 测验
- 开启阶段 5（task 子智能体委派——费曼项目的多线程概念拆解核心）
- 阶段 6（自定义工具 + Human-in-the-loop）
