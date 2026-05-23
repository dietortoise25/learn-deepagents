"""
阶段 4 — 文件系统管理上下文
让 Agent 突破 Token 限制，读写文件、检索内容
"""
import json, os, sys, time, threading
from dotenv import load_dotenv
load_dotenv()

from langchain_anthropic import ChatAnthropic
from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

model = ChatAnthropic(
    model="deepseek-v4-flash",
    anthropic_api_url="https://api.deepseek.com/anthropic",
)

# ============================================================
# FilesystemBackend — Agent 的「硬盘」
# ============================================================
# root_dir 指定 Agent 文件操作的根目录
# Agent 只能读写这个目录下的文件（安全边界）
backend = FilesystemBackend(root_dir="./agent-workspace", virtual_mode=True)
os.makedirs("./agent-workspace", exist_ok=True)

# ============================================================
# 创建带文件系统的 Agent
# ============================================================
agent = create_deep_agent(
    model=model,
    system_prompt="""你是一个 AI 研究助手，拥有文件系统能力。

重要：你必须真正调用工具，而不是描述你会怎么做！
❌ 错误：回复 "我来写文件..." 但不调用 write_file
✅ 正确：直接调用 write_file(path="...", content="...")

可用工具：
- write_file(path, content) → 创建或覆盖文件
- read_file(path) → 读取文件内容
- ls(path=".") → 列出目录下的文件和子目录
- glob(pattern) → 通配符搜索文件名（如 "**/*.md"）
- grep(pattern, path=".") → 在文件内容中搜索文本

强制规则：
1. 收到写文件请求 → 必须先调用 write_todos 规划，再立即调用 write_file
2. 长文本内容（>100字）→ 必须调用 write_file 写入，回复中只说"已保存到 xxx"
3. 操作完成后 → 在回复中确认文件路径""",
    backend=backend,
)


def stream_agent(prompt):
    """流式调用 + 旋转动画"""
    spinner = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    stop = [False]
    def spin():
        i = 0
        while not stop[0]:
            sys.stdout.write(f"\r  {spinner[i%10]} Agent 工作中...")
            sys.stdout.flush()
            time.sleep(0.15)
            i += 1
    t = threading.Thread(target=spin, daemon=True)
    t.start()
    try:
        result = agent.invoke({"messages": [{"role": "user", "content": prompt}]})
    finally:
        stop[0] = True
        t.join(timeout=0.3)
        sys.stdout.write("\r" + " "*40 + "\r")
    messages = result.get("messages", [])
    for msg in messages:
        content = getattr(msg, "content", None)
        if not content: continue
        if isinstance(content, list):
            for b in content:
                if b.get("type") == "thinking":
                    t = b.get("thinking","")[:150].replace("\n"," ")
                    if t.strip(): print(f"  💭 {t}...")
    last = messages[-1].content
    if isinstance(last, list):
        return "\n".join(b["text"] for b in last if b.get("type")=="text")
    return last


# ============================================================
# 演示任务
# ============================================================
tasks = [
    {
        "icon": "✍️",
        "title": "写入研究笔记",
        "prompt": "写一篇关于「反向传播算法」的费曼风格解释（200字左右），保存到文件 research/backpropagation.md。先用 write_todos 规划，再用 write_file 写入。",
    },
    {
        "icon": "🔍",
        "title": "文件检索演示",
        "prompt": "先用 ls 查看 agent-workspace 目录结构，然后用 glob 匹配 '*.md' 找到所有 Markdown 文件，最后用 grep 在这些文件中搜索包含「梯度」的内容。注意：glob 模式用 '*.md' 不要用 '**/*.md'。",
    },
    {
        "icon": "💻",
        "title": "代码讲解：FilesystemBackend",
        "prompt": "请展示完整的 FilesystemBackend 初始化代码（含注释），并逐行解释每行做什么。用表格列出 write_file、read_file、ls、glob、grep 五个工具的用途和参数。",
    },
]

answers = []
print("=" * 60)
print("📁 阶段 4：文件系统管理上下文\n")
for i, t in enumerate(tasks, 1):
    print(f"[{i}/3] {t['icon']} {t['title']}")
    answer = stream_agent(t["prompt"])
    answers.append({"icon": t["icon"], "title": t["title"], "md": answer})
    print(f"  ✅ 完成 ({len(answer)} 字符)\n")

# ============================================================
# 验证：展示生成的文件
# ============================================================
print("📂 验证 agent-workspace 目录内容：")
for root, dirs, files in os.walk("./agent-workspace"):
    for f in files:
        fp = os.path.join(root, f)
        size = os.path.getsize(fp)
        print(f"  📄 {fp} ({size} 字节)")

# ============================================================
# 生成 HTML 教案
# ============================================================
print("\n📄 生成教案...")
answers_json = json.dumps(answers, ensure_ascii=False)

html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>阶段 4：文件系统管理上下文 — 教案</title>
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
  <h1 class="page-title">阶段 4：文件系统管理上下文</h1>
  <p class="subtitle">Agent 突破 Token 限制 · 文件读写 + 检索实战 · 含代码讲解</p>
  <div id="root"></div>

  <div class="quiz-section">
    <h2>课后测验</h2>
    <div class="score-bar" id="score">已答：0/3</div>
    <div class="quiz-item">
      <div class="q-text">Q1: FilesystemBackend 的 root_dir 参数是做什么的？</div>
      <button onclick="check(this)">A. 指定 Agent 使用的 Python 版本</button>
      <button data-correct="true" onclick="check(this)">B. 限定 Agent 文件操作的根目录，作为安全边界</button>
      <button onclick="check(this)">C. 指定日志文件存放位置</button>
      <button onclick="check(this)">D. 配置模型缓存目录</button>
    </div>
    <div class="quiz-item">
      <div class="q-text">Q2: 下列哪个工具用来搜索文件内容而非文件名？</div>
      <button onclick="check(this)">A. ls</button>
      <button onclick="check(this)">B. glob</button>
      <button data-correct="true" onclick="check(this)">C. grep</button>
      <button onclick="check(this)">D. read_file</button>
    </div>
    <div class="quiz-item">
      <div class="q-text">Q3: 在费曼项目中，文件系统能力最适合做什么？</div>
      <button onclick="check(this)">A. 渲染前端 CSS 动画</button>
      <button onclick="check(this)">B. 处理用户登录认证</button>
      <button data-correct="true" onclick="check(this)">C. 持久化学习笔记 + 检索历史教案</button>
      <button onclick="check(this)">D. 压缩图片文件</button>
    </div>
  </div>

  <div class="footer">阶段 4 完成 — 文件系统能力已解锁 | 费曼项目贡献：笔记持久化</div>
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
    btn.parentElement.querySelectorAll('button').forEach(function(s) {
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

os.makedirs("lessons/phase-4", exist_ok=True)
output_path = "lessons/phase-4/filesystem-context.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"✅ 教案已生成：{output_path}")
print("=" * 60)
print("💡 费曼项目贡献：学习笔记持久化 + 历史教案检索 GET ✓")
