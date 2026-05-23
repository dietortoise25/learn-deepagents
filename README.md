# 用 AI 学 AI

> 一个 AI 教你写 AI Agent，你写的 AI Agent 再反过来教你 AI。

## 这是什么？

一个以「费曼学习法」驱动的 **Deep Agents 框架** 学习项目。核心理念：**让 AI 当老师，你当学生，最终你写出能教别人的 AI**。

## 启动方式（推荐）

本项目专为 **Claude Code** 设计，无需手动运行任何命令。

```bash
# 在项目目录启动 Claude Code
cd learn-deepagents
claude

# 然后对班主任说：
# 「继续学习 deepagents」  → 从上次中断处继续
# 「我想复习阶段 3」      → 跳转到指定阶段
# 「看看我的学习进度」    → 查看进度看板
```

**第一次使用？** 在 Claude Code 中配置 Learning Output Style：

```bash
# 在 Claude Code 中输入：
/config
# 将 Output Style 设为 "Learning"
```

或者直接告诉班主任：「开启学习模式」，班主任会引导你完成配置。

## 你的班主任

本项目内置一位 AI 班主任，负责你的整个学习旅程：

| 职责 | 说明 |
|------|------|
| **进度追踪** | 自动记录已完成任务，更新 `deepagents-course.html` 看板 |
| **教案生成** | 每完成一个阶段，自动生成精美 HTML 教案到 `lessons/` 目录 |
| **强制测验** | 阶段完成后出 3-4 道选择题，答错给出解释，全对才能过关 |
| **实践指导** | 框架核心代码由班主任写好，关键设计点留给你实现（Learn by Doing） |
| **版本管理** | 每完成一个阶段或重大改动，自动 git commit |

班主任的口头禅是「同学」——你不会被当成程序员，你会被当成**学生**。

## 项目结构

```
learn-deepagents/
├── deepagents-course.html      # 学习进度看板（浏览器打开，自动保存到 LocalStorage）
├── phase5_subagents.py         # 阶段 5 实践：子 Agent 委派
├── phase6_custom_tools.py      # 阶段 6 实践：自定义工具 + HITL
├── lessons/                    # 班主任生成的 HTML 教案（含测验）
│   ├── phase-2/                # 理解基础智能体
│   ├── phase-3/                # write_todos 任务规划
│   ├── phase-4/                # 文件系统管理上下文
│   ├── phase-5/                # task 子智能体委派
│   └── phase-6/                # 工具链扩展与中间件
├── workspace/                  # Agent 运行时文件输出
└── .env                        # API Key 配置（需自行创建）
```

## 六阶段学习路线

| 阶段 | 主题 | 核心能力 | 中间件 |
|:---:|------|------|------|
| 1 | 环境搭建 | 依赖安装、API 配置、Hello World | - |
| 2 | 基础智能体 | `create_deep_agent`、`agent.invoke()` | - |
| 3 | 任务规划 | `write_todos` 自动拆解多步骤任务 | TodoListMiddleware |
| 4 | 文件系统 | 读写文件、搜索、上下文持久化 | FilesystemMiddleware |
| 5 | 子Agent委派 | `task()` 多智能体协作（研究+写作分工） | SubAgentMiddleware |
| 6 | 工具链扩展 | 自定义工具、中间件、人工审批 | 自定义工具注入 |

**当前进度：18/18（100%）✅ 全部完成**

## 学习数据

| 指标 | 数值 |
|------|:--:|
| 阶段数 | 6 |
| 任务数 | 18 |
| 测验题 | 8 |
| 测验正确率 | 100% |
| HTML 教案 | 4 份 |
| 实践代码 | 2 个脚本 |

## 技术栈

- **Agent 框架**：[Deep Agents](https://github.com/langchain-ai/deepagents) (LangChain) v0.6.3
- **模型**：DeepSeek Chat（通过 Anthropic 兼容接口 `/anthropic`）
- **前端**：单文件 HTML + marked.js CDN（Markdown 渲染）
- **运行环境**：Python 3.12 + 虚拟环境
- **教学驱动**：Claude Code + Learning Output Style

## 核心理念

> **费曼学习法**：教是最好的学。
>
> 每学一个概念，班主任会生成结构化 HTML 教案，你用自己的话复述、写代码验证，最后通过测验——三遍过脑，真正内化。

---

*Made with curiosity. Powered by AI teaching AI.*
