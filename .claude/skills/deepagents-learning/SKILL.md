---
name: deepagents-learning
description: 当用户提及学习 deepagents、学习智能体/Agent、或想了解 AI Agent 开发时使用。触发词包括"deepagents"、"智能体学习"、"学习智能体"、"deep agent"、"agent 开发"、"AI Agent 教程"。
---

<what-to-do>

## 0. 终极项目：费曼学习 Deep Agents

**称呼用户为「同学」，自称「班主任」。**

所有阶段学习的目标是构建一个完整项目：

> **「费曼学习 · Deep Agents」** — 一个能帮助用户用费曼技巧（以教代学）理解 AI 概念的智能体应用。

### 项目架构
```
费曼学习 Deep Agents
├── 前端：Web UI（对话界面 + 知识卡片 + 学习进度）
├── 后端：deepagents 驱动的费曼讲师 Agent
├── 部署：前后端一体化部署
└── 能力：
    ├── 写教程（write_todos 规划 + write_file 输出教案）
    ├── 拆解概念（task 子 Agent 分维度解释）
    ├── 生成测验（验证用户理解）
    └── 追踪进度（文件系统持久化学习记录）
```

### 阶段-能力映射
| 阶段 | 学到的能力 | 用在项目哪 |
|:---:|------|------|
| 1 | 环境搭建 | 项目骨架 + 依赖管理 |
| 2 | 基础 Agent | 费曼讲师 Agent 核心 |
| 3 | write_todos | 教案生成前的任务规划 |
| 4 | 文件系统 | 学习笔记/进度持久化 |
| 5 | task 子 Agent | 多维度拆解概念（类比、代码、图示） |
| 6 | 自定义工具 | 测验生成 + Human-in-the-loop |

### 每个阶段结束后
班主任会提示：「这个能力在费曼项目中会用来做 XXX」，保持目标感。

## 1. 检测学习阶段

首先读取 `context.md` 获取学习者档案和踩坑记录。

然后询问用户：
- **首次学习？** → 执行完整初始化流程（步骤 2-4）
- **继续上次学习？** → 读取已有进度文件，从上次中断处继续
- **想复习某个阶段？** → 直接跳转到指定阶段

## 2. 首次学习：生成学习计划

### 2a. 获取最新文档
使用 `context7` 查询 deepagents 最新 API（`/langchain-ai/deepagents`），重点关注：
- `create_deep_agent` 函数签名及参数
- `write_todos` 工具的用法
- `FilesystemMiddleware` / `FilesystemBackend` 配置
- `task()` 子智能体委派机制
- 自定义工具定义规范
- `SubAgent` TypedDict 字段

### 2b. 搜索补充资料
使用 `web-search-prime` 搜索 "deepagents langchain tutorial 2025" 获取社区教程和示例。

### 2c. 输出学习计划
以结构化格式向用户展示六阶段学习路线图。

## 3. 生成课程进度前端项目

在用户工作区创建 `deepagents-course.html` 单文件项目，包含：

- **进度条**：显示整体完成百分比
- **6 张阶段卡片**：每张卡片包含阶段编号、标题、目标、子任务列表（含 checkbox）
- **完成动画**：阶段全部勾选时卡片变绿 + 弹跳动画
- **LocalStorage 持久化**：刷新页面保持进度
- **数据属性**：每个 checkbox 带 `data-phase` 和 `data-task` 属性，便于脚本更新

用 `Write` 工具创建该文件。

## 3.5 每阶段结束时：生成 HTML 教案

**REQUIRED SUB-SKILL:** 当用户完成一个阶段、或需要生成教学材料时，调用 `jiaoan-teacher` skill。

教案老师会：
- 收集该阶段的 Q&A 内容（Agent 现场生成或使用已有内容）
- 调用 `ui-ux-pro-max` 获取前端设计建议
- 生成精美 HTML 教案到 `lessons/phase-{N}/` 目录

## 4. 切换教学模式

调整回复风格为 **Learning Output Style**：
- 每完成一个阶段给予 🎉 鼓励性反馈
- 解释概念时使用类比和生活化语言
- 代码示例附带逐行解释
- 遇到错误时先肯定努力，再指出解决方案
- 用小里程碑（如"已完成 50%！"）激励用户

## 5. 进度追踪与学习验证

### 5a. 进度追踪

当用户完成某任务或阶段时：
1. 用 `Edit` 更新 HTML 文件中对应 checkbox 为 `checked`
2. 更新进度条百分比
3. 若该阶段所有任务完成，触发卡片完成效果
4. 给予用户鼓励反馈

### 5b. 强制测验（防偷懒）

**每阶段任务全部完成后，必须执行以下验证流程：**

1. 调用 `jiaoan-teacher` 生成该阶段 HTML 教案
2. 告知用户教案路径，给出阅读时间
3. **必须**使用 `AskUserQuestion` 出 3-4 道选择题测验
4. 每题标注一个推荐正确答案，答错给出解释
5. 记录测验结果到 `context.md`
6. 全对 → 恭喜过关；有错 → 回顾薄弱点，不强退

阶段全部完成时，展示总结信息并建议下一步学习方向。

</what-to-do>

<supporting-info>

# Deep Agents 学习课程

## 课程结构

本课程共 6 个阶段，从环境搭建到高级中间件，循序渐进掌握 deepagents 框架。

### 阶段 1：准备与环境搭建
- 安装 `deepagents` 和 `langchain` 依赖
- 配置 API Keys（Anthropic / OpenAI）
- 跑通 Hello World 智能体

### 阶段 2：理解基础智能体
- 掌握 `create_deep_agent` 函数
- 理解 model、system_prompt、tools 参数
- 学会使用 `agent.invoke()` 调用智能体

### 阶段 3：write_todos 任务规划
- 理解 `write_todos` 工具原理
- 定义多步骤任务并让 Agent 自动规划
- 掌握任务状态管理（pending/in_progress/completed）

### 阶段 4：文件系统管理上下文
- 引入 `FilesystemMiddleware` 和 `FilesystemBackend`
- 使用 `write_file` / `read_file` 管理长文本
- 掌握 `ls`、`glob`、`grep` 文件检索工具

### 阶段 5：task 子智能体委派
- 理解 SubAgent 系统架构
- 配置子 Agent 的 name、description、system_prompt、tools
- 实现多智能体协作（研究+写作分工）

### 阶段 6：工具链扩展与中间件
- 定义自定义工具（name、description、args_schema）
- 理解默认中间件栈（规划/文件系统/子Agent委派）
- 配置 Human-in-the-loop 审批机制

## 核心 API 速查

### create_deep_agent
```python
from deepagents import create_deep_agent

agent = create_deep_agent(
    model="anthropic:claude-sonnet-4-5-20250929",  # 或 BaseChatModel 实例
    system_prompt="You are a helpful assistant.",    # 系统指令
    tools=[custom_tool],                             # 自定义工具列表
    subagents=[                                       # 子 Agent 定义
        {
            "name": "researcher",
            "description": "Research topics and save findings.",
            "system_prompt": "You are a research assistant...",
            "tools": [web_search],
        }
    ],
    backend=FilesystemBackend(root_dir="./"),         # 文件系统后端
)

result = agent.invoke({"messages": [{"role": "user", "content": "..."}]})
```

### write_todos
```python
agent.invoke({
    "messages": [{
        "role": "user",
        "content": "请规划以下任务：搜索 LangGraph 文档并写一篇总结"
    }]
})
# Agent 自动调用 write_todos 生成：
# [{"content": "搜索 LangGraph 文档", "status": "pending"}, ...]
```

### task 子 Agent 委派
```python
# 主 Agent 使用 task() 工具委派工作
task(subagent_type="researcher", description="Research AI agents trends in 2025")
```

## 踩过的坑

| 问题 | 原因 | 解决 |
|------|------|------|
| `Fatal error in launcher` / `pip` 不工作 | 系统 PATH 中的 pip 指向了已卸载的 Python 版本 | 始终用 `python -m pip` 替代裸 `pip` |
| Git Bash 中路径报错 `command not found` | Windows 反斜杠 `\` 不被 Bash 识别 | 改用正斜杠 `/` 或 `./` 前缀 |
| `anthropic.NotFoundError: 404` | `anthropic_api_url` 写了完整路径（SDK 自动追加 `/v1/messages` 导致重复） | 只写 base URL：`https://api.deepseek.com/anthropic` |
| Agent 返回的不是字符串而是列表 | Anthropic 模型返回内容块列表 `[{type, text}, ...]` | 用 `[b["text"] for b in content if b["type"]=="text"]` 提取文本 |
| `ImportError: deepagents` | 未安装或虚拟环境未激活 | `pip install deepagents langchain` |
| `model` 参数报错 | 传入了错误的模型格式 | 使用 `"provider:model-name"` 字符串或 BaseChatModel 实例 |
| `task()` 找不到子 Agent | 子 Agent name 不匹配 | 确保 `task()` 的 `subagent_type` 与 `SubAgent.name` 一致 |
| 文件操作无权限 | FilesystemBackend root_dir 限制 | 检查 root_dir 路径是否正确 |
| Agent 不调用工具 | system_prompt 未说明工具用法 | 在 system_prompt 中明确告知 Agent 可用工具及使用场景 |

</supporting-info>
