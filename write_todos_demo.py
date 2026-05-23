"""
阶段 3 — write_todos 任务规划
流式输出，让你看到 Agent 实时思考过程
"""
import json, os, sys, time, threading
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
    system_prompt="""你是一个 AI 课程规划师。执行复杂任务时，你必须先用 write_todos 工具列出详细的待办清单。

规划规则：
1. 每个任务的 content 要具体可执行
2. 状态只能选 pending / in_progress / completed
3. 同一时间只有一个 in_progress 任务
4. 任务完成后立刻标记为 completed
5. 用 Markdown 格式回复""",
)

# ============================================================
# 流式输出辅助函数
# ============================================================
def stream_agent(prompt):
    """流式调用 Agent，实时打印思考过程 + 最终结果"""
    print("  🔄 开始...")

    # 用 stream 获取实时反馈
    last_content = ""
    spinner = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    stop_spin = [False]

    def spin():
        i = 0
        while not stop_spin[0]:
            sys.stdout.write(f"\r  {spinner[i % len(spinner)]} Agent 正在思考...")
            sys.stdout.flush()
            time.sleep(0.15)
            i += 1

    t = threading.Thread(target=spin, daemon=True)
    t.start()

    try:
        result = agent.invoke({"messages": [{"role": "user", "content": prompt}]})
    finally:
        stop_spin[0] = True
        t.join(timeout=0.3)
        sys.stdout.write("\r" + " " * 40 + "\r")
        sys.stdout.flush()

    # 提取思考过程并展示
    messages = result.get("messages", [])
    for msg in messages:
        content = getattr(msg, "content", None)
        if not content:
            continue
        if isinstance(content, list):
            for block in content:
                if block.get("type") == "thinking":
                    thinking = block.get("thinking", "")
                    if thinking:
                        short = thinking[:150].replace("\n", " ")
                        print(f"  💭 {short}...")
                elif block.get("type") == "text":
                    # 不在这里打印全部，末尾统一输出
                    pass

    # 提取最后的纯文本回复
    last_msg = messages[-1]
    raw = last_msg.content
    if isinstance(raw, list):
        answer = "\n".join(b["text"] for b in raw if b.get("type") == "text")
    else:
        answer = raw

    print(f"  ✅ 完成 ({len(answer)} 字符)")
    return answer


# ============================================================
# 任务列表
# ============================================================
tasks = [
    {
        "icon": "📋",
        "title": "任务规划演示",
        "prompt": "请帮我规划一个任务：搜索 LangGraph 的核心功能，写一份 3 句话的中文总结。先用 write_todos 列清单，再执行。",
    },
    {
        "icon": "🏗️",
        "title": "费曼项目拆解",
        "prompt": f"我们的终极项目是「费曼学习 · Deep Agents」智能体应用（前端 Web UI + 后端 deepagents + 部署）。请用 write_todos 拆解 5-7 个开发步骤。每个步骤要有具体交付物。",
    },
]

answers = []
print("=" * 60)
print("🚀 阶段 3：write_todos 任务规划（流式模式）\n")
for i, t in enumerate(tasks, 1):
    print(f"[{i}/2] {t['icon']} {t['title']}")
    answer = stream_agent(t["prompt"])
    answers.append({"icon": t["icon"], "title": t["title"], "md": answer})
    print()

# ============================================================
# 生成 HTML 教案
# ============================================================
print("📄 正在生成教案...")

answers_json = json.dumps(answers, ensure_ascii=False)

# 用双大括号转义所有花括号文字
quiz_q2_text = json.dumps('B. 一个字典列表 [{"content":"...", "status":"pending"}]', ensure_ascii=False)

html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>阶段 3：write_todos 任务规划 — 教案</title>
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<style>
  :root {
    --bg: #0f172a; --card: #1e293b; --text: #e2e8f0;
    --muted: #94a3b8; --accent: #38bdf8; --border: #334155;
    --code-bg: #0d1117; --yellow: #fbbf24;
  }
  * { margin:0; padding:0; box-sizing:border-box; }
  body {
    font-family: 'Inter','Segoe UI',system-ui,sans-serif;
    background: var(--bg); color: var(--text);
    min-height:100vh; padding:2rem; line-height:1.8;
  }
  .container { max-width:820px; margin:0 auto; }
  h1.page-title {
    font-size:2rem; font-weight:800;
    background: linear-gradient(135deg, var(--accent), #818cf8);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    margin-bottom:0.5rem;
  }
  .subtitle { color:var(--muted); margin-bottom:2.5rem; font-size:0.95rem; }
  .answer-card {
    background:var(--card); border:1px solid var(--border);
    border-radius:14px; padding:2rem; margin-bottom:1.5rem;
  }
  .card-title { font-size:1.35rem; font-weight:700; margin-bottom:1.25rem; }
  .md-body h2 { color:var(--accent); font-size:1.2rem; margin:1.6rem 0 0.7rem; border-left:3px solid var(--accent); padding-left:0.75rem; }
  .md-body h3 { color:var(--text); font-size:1.05rem; margin:1.2rem 0 0.5rem; font-weight:600; }
  .md-body p { margin-bottom:0.85rem; }
  .md-body ul, .md-body ol { margin:0.5rem 0 1rem 1.5rem; }
  .md-body li { margin-bottom:0.35rem; }
  .md-body strong { color:var(--yellow); font-weight:600; }
  .md-body code { background:var(--code-bg); color:#7ee787; padding:0.15em 0.4em; border-radius:4px; font-size:0.9em; }
  .md-body pre { background:var(--code-bg); border:1px solid var(--border); border-radius:8px; padding:1.25rem; overflow-x:auto; margin:1rem 0; font-size:0.85rem; }
  .md-body pre code { background:none; padding:0; color:#c9d1d9; }
  .md-body blockquote { border-left:3px solid var(--accent); padding-left:1rem; margin:1rem 0; color:var(--muted); font-style:italic; }
  .md-body table { width:100%; border-collapse:collapse; margin:1rem 0; }
  .md-body th, .md-body td { border:1px solid var(--border); padding:0.55rem 0.8rem; text-align:left; }
  .md-body th { background:#1a2332; color:var(--accent); font-weight:600; }
  .footer { text-align:center; margin-top:2.5rem; color:var(--muted); font-size:0.85rem; }

  .quiz-section {
    background:var(--card); border:2px solid var(--accent);
    border-radius:14px; padding:2rem; margin-top:2rem;
  }
  .quiz-section h2 { color:var(--accent); margin-bottom:1.5rem; }
  .quiz-item { margin-bottom:1.5rem; }
  .quiz-item .q-text { font-weight:600; margin-bottom:0.6rem; }
  .quiz-item button {
    display:block; width:100%; text-align:left;
    background:var(--bg); border:1px solid var(--border);
    color:var(--text); padding:0.6rem 1rem; border-radius:8px;
    cursor:pointer; margin-bottom:0.35rem; font-size:0.9rem;
    transition: all 0.2s;
  }
  .quiz-item button:hover { border-color:var(--accent); }
  .quiz-item button.correct { background:#064e3b; border-color:#4ade80; color:#4ade80; }
  .quiz-item button.wrong { background:#450a0a; border-color:#f87171; color:#f87171; }
  .score-bar { font-size:1rem; color:var(--yellow); margin-bottom:1.5rem; }
</style>
</head>
<body>
<div class="container">
  <h1 class="page-title">阶段 3：write_todos 任务规划</h1>
  <p class="subtitle">Agent 自动规划 · 流式输出 · 费曼项目第一步拆解</p>
  <div id="root"></div>

  <div class="quiz-section">
    <h2>课后测验</h2>
    <div class="score-bar" id="score">已答：0/3</div>
    <div class="quiz-item">
      <div class="q-text">Q1: write_todos 中每个任务有几个状态？</div>
      <button onclick="check(this)">A. 2 个：todo / done</button>
      <button data-correct="true" onclick="check(this)">B. 3 个：pending / in_progress / completed</button>
      <button onclick="check(this)">C. 4 个：backlog / todo / doing / done</button>
      <button onclick="check(this)">D. 无限个，可自定义状态名</button>
    </div>
    <div class="quiz-item">
      <div class="q-text">Q2: write_todos 的正确数据结构是？</div>
      <button onclick="check(this)">A. 一个字符串数组</button>
      <button data-correct="true" onclick="check(this)">B. 一个字典列表 [{content, status}]</button>
      <button onclick="check(this)">C. 一个 JSON 字符串</button>
      <button onclick="check(this)">D. 一个 Markdown 表格</button>
    </div>
    <div class="quiz-item">
      <div class="q-text">Q3: 费曼项目中，write_todos 最适合用在哪？</div>
      <button onclick="check(this)">A. 前端 CSS 动画</button>
      <button onclick="check(this)">B. 服务器部署配置</button>
      <button data-correct="true" onclick="check(this)">C. 教案生成前的任务拆解与步骤规划</button>
      <button onclick="check(this)">D. API Key 加密存储</button>
    </div>
  </div>

  <div class="footer">阶段 3 完成 — write_todos 能力已解锁</div>
</div>

<script>
  var lessons = """ + answers_json + """;

  var root = document.getElementById('root');
  lessons.forEach(function(item) {
    var card = document.createElement('div');
    card.className = 'answer-card';
    card.innerHTML = '<div class="card-title">' + item.icon + ' ' + item.title + '</div>'
                   + '<div class="md-body">' + marked.parse(item.md) + '</div>';
    root.appendChild(card);
  });

  var answered = 0, correct = 0;
  function check(btn) {
    if (btn.disabled) return;
    answered++;
    var isCorrect = btn.hasAttribute('data-correct');
    if (isCorrect) { correct++; btn.classList.add('correct'); btn.textContent += ' ✓'; }
    else { btn.classList.add('wrong'); btn.textContent += ' ✗'; }
    var siblings = btn.parentElement.querySelectorAll('button');
    siblings.forEach(function(s) {
      s.disabled = true;
      if (s.hasAttribute('data-correct')) s.classList.add('correct');
    });
    document.getElementById('score').textContent = '已答：' + answered + '/3，正确：' + correct;
    if (answered === 3) {
      document.getElementById('score').textContent += correct === 3 ? ' 🎉 满分！' : ' 回顾教案再试一次';
    }
  }
</script>
</body>
</html>"""

os.makedirs("lessons/phase-3", exist_ok=True)
output_path = "lessons/phase-3/write-todos-planning.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"✅ 教案已生成：{output_path}")
print("   双击在浏览器中打开，内嵌测验等你挑战！")
print("=" * 60)
print("💡 费曼项目贡献：教案生成前的任务规划能力 GET ✓")
