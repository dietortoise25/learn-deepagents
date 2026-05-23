"""
阶段 1 — Hello World 智能体
Anthropic 兼容接口 + DeepSeek V4 Flash + .env 配置
"""
from dotenv import load_dotenv
load_dotenv()  # 自动读取 .env 文件中的变量

from langchain_anthropic import ChatAnthropic
from deepagents import create_deep_agent

# 1. 配置模型 — Anthropic 兼容接口，指向 DeepSeek 服务
model = ChatAnthropic(
    model="deepseek-v4-flash",                              # 模型名透传给 DeepSeek
    anthropic_api_url="https://api.deepseek.com/anthropic",
    # API Key 自动从 ANTHROPIC_API_KEY 环境变量读取
)

# 2. 创建智能体
agent = create_deep_agent(
    model=model,
    system_prompt="你是一个友好的中文助手，用中文回答问题。",
)

# 3. 调用智能体
print("🤖 Agent 正在思考...\n")
result = agent.invoke({
    "messages": [{"role": "user", "content": "什么是 deep agent？用3句话简要说明。"}]
})

# 4. 输出结果 — deepagents 返回内容块列表，需提取纯文本
content = result["messages"][-1].content
if isinstance(content, list):
    # Anthropic 模型返回 [{"type":"text","text":"..."}, ...]
    text_parts = [block["text"] for block in content if block.get("type") == "text"]
    print("\n".join(text_parts))
else:
    # OpenAI 兼容模型返回纯字符串
    print(content)
