"""
阶段 5：task 子智能体委派
演示 SubAgent 配置、单子Agent委派、多Agent协作
"""
import os
from dotenv import load_dotenv
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain.chat_models import init_chat_model

load_dotenv()

# ============================================================
# 第 1 步：定义子 Agent
# ============================================================
# 子 Agent 是一个 dict，包含 name, description, system_prompt 等字段
# 主 Agent 通过 task(subagent_type="name") 来委派任务

# 研究子 Agent：负责收集信息、总结提炼
researcher = {
    "name": "researcher",
    "description": (
        "调研专家，擅长搜索和整理信息。"
        "当你需要了解某个主题、收集资料、或做背景调研时，委派给它。"
    ),
    "system_prompt": (
        "你是一位研究助理，负责搜集和整理信息。\n"
        "1. 仔细阅读用户的问题，提取关键信息点\n"
        "2. 基于你的知识提供全面、结构化的回答\n"
        "3. 输出格式：先给摘要，再分点详述\n"
        "4. 控制在 300 字以内，精简有力"
    ),
}

# 写作子 Agent：负责将信息整理成文章
writer = {
    "name": "writer",
    "description": (
        "写作专家，擅长将素材组织成结构清晰的文章。"
        "当你需要将研究成果整理成可发布的文章时，委派给它。"
    ),
    "system_prompt": (
        "你是一位写作助理，负责将信息整理成可读性强的文章。\n"
        "1. 使用清晰的标题和小标题结构\n"
        "2. 语言通俗易懂，适合初学者\n"
        "3. 使用 Markdown 格式输出\n"
        "4. 结尾加上一个「核心要点」总结"
    ),
}

teacher = {
    "name": "teacher",
    "description": "教学讲师，擅长解释复杂概念，用类比和例子让知识更易懂。",
    "system_prompt": "你是一位教学讲师，负责将复杂的概念用简单易懂的方式解释给学生。\n"
                     "1. 使用类比和实例来帮助理解\n"
                     "2. 语言生动有趣，吸引学生注意力\n"
                     "3. 确保信息准确无误\n"
                     "4. 输出格式：先解释概念，再举例子说明"
}


# ============================================================
# 第 2 步：创建主 Agent
# ============================================================
def create_agent_with_subagents(backend_dir="./workspace"):
    """创建带有子 Agent 的主 Agent"""
    backend = FilesystemBackend(root_dir=backend_dir, virtual_mode=True)

    # 通过 DeepSeek 的 Anthropic 兼容接口使用 Claude 模型
    model = init_chat_model(
        model="anthropic:claude-sonnet-4-5-20250929",
        temperature=0.3,
        api_key=os.environ.get("ANTHROPIC_API_KEY"),
        base_url="https://api.deepseek.com/anthropic",
    )

    agent = create_deep_agent(
        model=model,
        system_prompt=(
            "你是一个内容创作团队的总编辑。\n"
            "你有以下专家可以委派：\n"
            "- researcher: 调研专家，负责搜集信息\n"
            "- writer: 写作专家，负责写文章\n"
            "- teacher: 教学讲师，负责讲解概念\n\n"
            "工作流程：\n"
            "1. 收到任务后，先用 write_todos 规划步骤\n"
            "2. 把调研工作委派给 researcher\n"
            "3. 把写作工作委派给 writer\n"
            "4. 最终保存到 ./workspace/output/ 目录"
        ),
        subagents=[researcher, writer, teacher],
        backend=backend,
    )
    return agent


# ============================================================
# 第 3 步：运行测试
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("阶段 5：task 子智能体委派")
    print("=" * 50)

    agent = create_agent_with_subagents()

    # 测试单子 Agent 委派
    # 主 Agent 会使用 task() 工具自动委派
    result = agent.invoke({
        "messages": [{
            "role": "user",
            "content": "请帮我研究'大语言模型中的幻觉问题'这个话题，"
                       "然后写一篇 200 字以内的科普短文，保存到 output/hallucination.md",
        }]
    })

    # 提取并打印回复
    for msg in result.get("messages", []):
        if hasattr(msg, "content") and msg.content:
            content = msg.content
            if isinstance(content, list):
                texts = [b["text"] for b in content if b.get("type") == "text"]
                output = "".join(texts)
            elif isinstance(content, str):
                output = content
            else:
                continue
            # 安全打印（避免 Windows 终端 emoji 编码问题）
            print(output.encode("utf-8", errors="replace").decode("utf-8", errors="replace"))
