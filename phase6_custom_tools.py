"""
阶段 6：工具链扩展与中间件
演示自定义工具定义、中间件栈架构、Human-in-the-loop 审批
"""
import os
from dotenv import load_dotenv
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

# ============================================================
# 第 1 步：定义自定义工具
# ============================================================
# 方式一：普通函数 + 类型注解 + docstring（Agent 自动解析参数名和描述）
# 方式二：@tool 装饰器（更精细的控制）

def save_learning_note(topic: str, content: str) -> str:
    """保存学习笔记到本地文件。

    使用场景：当用户说「记下来」「保存笔记」「记录一下」时调用。
    参数 topic 是笔记标题，content 是笔记正文。
    """
    import os
    note_dir = "./workspace/notes"
    os.makedirs(note_dir, exist_ok=True)
    filename = f"{topic.replace(' ', '_')}.md"
    filepath = os.path.join(note_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"# {topic}\n\n{content}\n")
    return f"笔记已保存到 {filepath}"


def get_learning_progress() -> str:
    """查看当前学习进度。

    使用场景：当用户问「进度如何」「学到哪了」「还有多少」时调用。
    """
    import os
    notes_dir = "./workspace/notes"
    if not os.path.exists(notes_dir):
        return "还没有学习笔记，继续加油！"
    files = os.listdir(notes_dir)
    return f"已记录 {len(files)} 篇学习笔记：{', '.join(files)}"


def generate_quiz(topic: str) -> str:
    """根据指定主题生成一道选择题。

    使用场景：当用户说「考考我」「出题」「测验」时调用。
    参数 topic 是题目主题。
    返回值是格式化的题目字符串，包含题目、4个选项，以及正确答案标记。"""
    # 这里我们简单实现一个示例题目，实际应用中可以调用外部 API 或使用更复杂的逻辑生成题目
    question = f"以下关于 {topic} 的说法中，哪个是正确的？"
    options = [
        "A. 选项一",
        "B. 选项二",
        "C. 选项三",
        "D. 选项四",
    ]
    correct_answer = "B"  # 假设 B 是正确答案
    return f"{question}\n" + "\n".join(options) + f"\n正确答案：{correct_answer}"


# ============================================================
# 第 2 步：理解中间件栈
# ============================================================
# deepagents 默认注册的中间件（按执行顺序）：
#
#   TodoListMiddleware          → write_todos 工具
#   FilesystemMiddleware        → write_file, read_file, ls, glob, grep
#   SubAgentMiddleware           → task() 委派工具
#   SummarizationMiddleware      → 长对话自动摘要
#   AnthropicPromptCachingMiddleware → Anthropic 缓存优化
#   PatchToolCallsMiddleware     → 修复被中断的工具调用
#
# 你可以通过 middleware 参数添加自定义中间件：
#   agent = create_deep_agent(..., middleware=[MyCustomMiddleware()])


# ============================================================
# 第 3 步：Human-in-the-loop 审批
# ============================================================
# 场景：删除文件、发邮件等危险操作需要人工确认
# 必须配置 checkpointer（MemorySaver 或持久化方案）

def create_agent_with_hitl(backend_dir="./workspace"):
    """创建带人工审批的 Agent"""
    backend = FilesystemBackend(root_dir=backend_dir, virtual_mode=True)
    checkpointer = MemorySaver()

    model = init_chat_model(
        model="anthropic:claude-sonnet-4-5-20250929",
        temperature=0.3,
        api_key=os.environ.get("ANTHROPIC_API_KEY"),
        base_url="https://api.deepseek.com/anthropic",
    )

    agent = create_deep_agent(
        model=model,
        system_prompt=(
            "你是一个学习助手。你可以：\n"
            "- 用 save_learning_note 保存笔记\n"
            "- 用 get_learning_progress 查看进度\n"
            "- 用 generate_quiz 出题测验\n"
            "- 用 write_file 写文件（需审批）"
        ),
        tools=[save_learning_note, get_learning_progress, generate_quiz],
        backend=backend,
        # ===== Human-in-the-loop 配置 =====
        interrupt_on={
            "write_file": True,           # 写文件前需人工审批
            "edit_file": True,            # 编辑文件前需审批
            # save_learning_note 不加 → 自动通过
            # get_learning_progress 不加 → 自动通过
        },
        checkpointer=checkpointer,        # 必须！否则 interrupt_on 不生效
    )
    return agent


# ============================================================
# 第 4 步：运行测试
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("阶段 6：工具链扩展与中间件")
    print("=" * 50)

    agent = create_agent_with_hitl()

    # 测试 1：自定义工具（无审批）
    result = agent.invoke(
        {
            "messages": [{
                "role": "user",
                "content": "我刚刚学了 SubAgent 委派机制，帮我记下来："
                           "主 Agent 通过 task(subagent_type='名称') 委派子 Agent，"
                           "子 Agent 的 description 字段是关键决策依据。"
            }]
        },
        config={"configurable": {"thread_id": "phase6-demo"}},
    )

    # 提取回复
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
            print(output.encode("utf-8", errors="replace").decode("utf-8", errors="replace"))

    print("\n--- 测试 2：查看学习进度 ---")
    result2 = agent.invoke(
        {
            "messages": [{
                "role": "user",
                "content": "帮我看看目前的学习进度如何？"
            }]
        },
        config={"configurable": {"thread_id": "phase6-demo"}},
    )
    for msg in result2.get("messages", []):
        if hasattr(msg, "content") and msg.content:
            content = msg.content
            if isinstance(content, list):
                texts = [b["text"] for b in content if b.get("type") == "text"]
                output = "".join(texts)
            elif isinstance(content, str):
                output = content
            else:
                continue
            print(output.encode("utf-8", errors="replace").decode("utf-8", errors="replace"))
