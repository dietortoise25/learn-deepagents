"""
阶段 2 — 理解基础智能体
Agent 生成 Markdown → HTML 用 marked.js 渲染
"""
import json
from dotenv import load_dotenv
load_dotenv()

from langchain_anthropic import ChatAnthropic
from deepagents import create_deep_agent

model = ChatAnthropic(
    model="deepseek-v4-flash",
    anthropic_api_url="https://api.deepseek.com/anthropic",
)

agent = create_deep_agent(
    model=model,
    system_prompt="你是一个 AI 架构讲师，善于用类比和生活化语言解释技术概念。用 Markdown 格式作答，适当使用标题、列表、加粗和代码块。",
)

questions = [
    {
        "id": "q1", "icon": "🧩",
        "title": "create_deep_agent 是什么？",
        "prompt": "用生活化的类比解释什么是 create_deep_agent 函数？请使用标题、子标题、列表组织你的回答，让它适合直接渲染为 HTML 正文。不要用代码块包裹整个回答。",
    },
    {
        "id": "q2", "icon": "🏢",
        "title": "三大参数的公司类比",
        "prompt": "deepagents 的 system_prompt、tools、subagents 三个参数分别像什么？用公司组织架构来比喻。用标题、列表结构组织内容。不要用代码块包裹整个回答。",
    },
    {
        "id": "q3", "icon": "📨",
        "title": "agent.invoke() 的输入输出",
        "prompt": "agent.invoke() 的输入和输出是怎样的数据结构？分别举一个具体例子，用标题和代码块展示。",
    },
]

# 收集回复
answers = []
for i, q in enumerate(questions, 1):
    print(f"[{i}/3] {q['icon']} 正在生成：{q['title']}...", end=" ", flush=True)
    result = agent.invoke({"messages": [{"role": "user", "content": q["prompt"]}]})
    content = result["messages"][-1].content
    if isinstance(content, list):
        text = "\n".join(b["text"] for b in content if b.get("type") == "text")
    else:
        text = content
    answers.append({"icon": q["icon"], "title": q["title"], "md": text})
    print("✓")

# 把 markdown 存为 JSON，注入 HTML 后用 marked.js 渲染
answers_json = json.dumps(answers, ensure_ascii=False)

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>阶段 2：理解基础智能体 — 教案</title>
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<style>
  :root {{
    --bg: #0f172a; --card: #1e293b; --text: #e2e8f0;
    --muted: #94a3b8; --accent: #38bdf8; --border: #334155;
    --code-bg: #0d1117; --yellow: #fbbf24;
  }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{
    font-family: 'Inter','Segoe UI',system-ui,sans-serif;
    background: var(--bg); color: var(--text);
    min-height:100vh; padding:2rem; line-height:1.8;
  }}
  .container {{ max-width:820px; margin:0 auto; }}
  h1.page-title {{
    font-size:2rem; font-weight:800;
    background: linear-gradient(135deg, var(--accent), #818cf8);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    margin-bottom:0.5rem;
  }}
  .subtitle {{ color:var(--muted); margin-bottom:2.5rem; font-size:0.95rem; }}
  .answer-card {{
    background:var(--card); border:1px solid var(--border);
    border-radius:14px; padding:2rem; margin-bottom:1.5rem;
    transition: border-color 0.3s;
  }}
  .answer-card:hover {{ border-color: var(--accent); }}
  .card-title {{ font-size:1.35rem; font-weight:700; margin-bottom:1.25rem; }}

  /* ——— marked.js 渲染后的内容样式 ——— */
  .answer-card h2 {{
    color:var(--accent); font-size:1.2rem; margin:1.6rem 0 0.7rem;
    border-left:3px solid var(--accent); padding-left:0.75rem;
  }}
  .answer-card h3 {{
    color:var(--text); font-size:1.05rem; margin:1.2rem 0 0.5rem;
    font-weight:600;
  }}
  .answer-card p {{ margin-bottom:0.85rem; }}
  .answer-card ul, .answer-card ol {{ margin:0.5rem 0 1rem 1.5rem; }}
  .answer-card li {{ margin-bottom:0.35rem; }}
  .answer-card strong {{ color:var(--yellow); font-weight:600; }}
  .answer-card em {{ color:var(--accent); font-style:italic; }}
  .answer-card code {{
    background:var(--code-bg); color:#7ee787;
    padding:0.15em 0.4em; border-radius:4px; font-size:0.9em;
  }}
  .answer-card pre {{
    background:var(--code-bg); border:1px solid var(--border);
    border-radius:8px; padding:1.25rem; overflow-x:auto;
    margin:1rem 0; font-size:0.85rem; line-height:1.6;
  }}
  .answer-card pre code {{ background:none; padding:0; color:#c9d1d9; }}
  .answer-card blockquote {{
    border-left:3px solid var(--accent); padding-left:1rem;
    margin:1rem 0; color:var(--muted); font-style:italic;
  }}
  .answer-card table {{
    width:100%; border-collapse:collapse; margin:1rem 0;
  }}
  .answer-card th, .answer-card td {{
    border:1px solid var(--border); padding:0.55rem 0.8rem; text-align:left;
  }}
  .answer-card th {{ background:#1a2332; color:var(--accent); font-weight:600; }}
  .answer-card hr {{ border:none; border-top:1px solid var(--border); margin:1.5rem 0; }}
  .answer-card img {{ max-width:100%; border-radius:8px; }}
  .answer-card a {{ color:var(--accent); text-decoration:underline; }}
  .footer {{
    text-align:center; margin-top:2.5rem; color:var(--muted); font-size:0.85rem;
  }}
</style>
</head>
<body>
<div class="container">
  <h1 class="page-title">阶段 2：理解基础智能体</h1>
  <p class="subtitle">由 DeepSeek V4 Flash 生成 · Agent 自主作答 · marked.js 渲染</p>
  <div id="root"></div>
  <div class="footer">✅ 阶段 2 完成 — 你已理解 Agent 的三要素（大脑 · 身体 · 执行）</div>
</div>

<script>
  const answers = {answers_json};

  const root = document.getElementById('root');
  answers.forEach(a => {{
    const card = document.createElement('div');
    card.className = 'answer-card';
    card.innerHTML = '<div class="card-title">' + a.icon + ' ' + a.title + '</div>'
                   + '<div class="md-body">' + marked.parse(a.md) + '</div>';
    root.appendChild(card);
  }});
</script>
</body>
</html>"""

output_path = "phase2-lesson.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"\n✅ 教案已生成：{output_path}")
print("   双击在浏览器中打开，Markdown 会自动渲染为精美排版！")
