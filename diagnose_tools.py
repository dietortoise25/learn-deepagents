"""诊断：测试 DeepSeek 模型是否支持工具调用"""
from dotenv import load_dotenv
load_dotenv()

from langchain_anthropic import ChatAnthropic
from deepagents import create_deep_agent

model = ChatAnthropic(
    model="deepseek-v4-flash",
    anthropic_api_url="https://api.deepseek.com/anthropic",
)

# 最简单的测试：给一个必须用工具才能完成的任务
agent = create_deep_agent(
    model=model,
    system_prompt="你是一个助手。你必须使用 write_todos 工具来完成任务。",
)

print("🔧 测试：Agent 是否会真正调用 write_todos？\n")
result = agent.invoke({
    "messages": [{"role": "user", "content": "请用 write_todos 列一个包含2个任务的待办清单，然后回复'已完成'"}]
})

# 检查消息历史中是否有工具调用
msgs = result.get("messages", [])
print(f"消息总数：{len(msgs)}")
for i, msg in enumerate(msgs):
    mtype = getattr(msg, "type", "unknown")
    content = getattr(msg, "content", "")
    tool_calls = getattr(msg, "tool_calls", None)
    print(f"\n  [{i}] type={mtype}")
    if isinstance(content, str) and len(content) > 200:
        content = content[:200] + "..."
    print(f"      content={content}")
    if tool_calls:
        print(f"      tool_calls={tool_calls}")
