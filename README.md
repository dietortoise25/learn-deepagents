# 用 AI 学 AI

> 一个 AI 教你写 AI Agent，你写的 AI Agent 再反过来教你 AI。

## 这是什么？

一个以「费曼学习法」驱动的 **Deep Agents 框架** 学习项目。核心思路：**让 AI 当老师，你当学生，最终你写出能教别人的 AI**。

## 项目结构

```
learn-deepagents/
├── deepagents-course.html      # 学习进度看板（浏览器打开，自动保存）
├── phase5_subagents.py         # 阶段 5 实践代码（子Agent委派）
├── lessons/                    # AI 生成的 HTML 教案
│   ├── phase-2/                # 基础智能体
│   ├── phase-3/                # 任务规划
│   ├── phase-4/                # 文件系统
│   └── phase-5/                # 子Agent委派
└── workspace/                  # Agent 运行时文件输出
```

## 六阶段学习路线

| 阶段 | 主题 | 核心能力 |
|:---:|------|------|
| 1 | 环境搭建 | 依赖安装、API 配置、Hello World |
| 2 | 基础智能体 | `create_deep_agent`、`agent.invoke()` |
| 3 | 任务规划 | `write_todos` 自动拆解多步骤任务 |
| 4 | 文件系统 | 读写文件、搜索、上下文持久化 |
| 5 | 子Agent委派 | `task()` 多智能体协作（研究+写作分工） |
| 6 | 工具链扩展 | 自定义工具、中间件、人工审批 |

**当前进度：15/18（83%）**

## 快速开始

```bash
# 1. 创建虚拟环境
python -m venv deepagents-env
source deepagents-env/Scripts/activate  # Windows
# source deepagents-env/bin/activate    # macOS/Linux

# 2. 安装依赖
pip install deepagents langchain langchain-anthropic python-dotenv

# 3. 配置 API Key
cp .env.example .env  # 编辑 .env 填入你的 API Key

# 4. 打开进度看板
# 浏览器打开 deepagents-course.html

# 5. 运行实践代码
python phase5_subagents.py
```

## 核心理念

> **费曼学习法**：教是最好的学。
>
> 每学一个概念，AI 会生成结构化的 HTML 教案，你用自己的话复述、写代码验证，最后通过测验——三遍过脑，真正内化。

## 技术栈

- **Agent 框架**：[Deep Agents](https://github.com/langchain-ai/deepagents) (LangChain)
- **模型**：DeepSeek Chat（通过 Anthropic 兼容接口）
- **前端**：单文件 HTML（marked.js 渲染 Markdown）
- **运行环境**：Python 3.12 + 虚拟环境

---

*Made with curiosity. Powered by AI teaching AI.*
