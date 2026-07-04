# JD-Agent · 中文简历智能优化 Agent

命令行运行 → 读取目标岗位 JD 和你的简历 → AI 分析匹配差距 → 生成优化后的简历 → **反思循环自评改进** → 输出一份精美排版的 HTML 简历（可浏览器打开、另存为 PDF）。

> 灵感来自开源项目 Resume-Matcher，做成聚焦的极简自研版，并**额外加入 Reflexion 反思循环**（原项目核心流程没有），以体现 Agent 的自主性。

---

## 一、这是什么

一个把「投什么岗，就把简历往什么岗上打磨」这件事自动化的命令行 Agent：

1. **读输入**：统一文本提取，支持 `txt` / `pdf`（简历和 JD 复用同一个函数）。
2. **分析**：对照 JD 给当前简历打分、找差距、给修改建议。
3. **生成**：基于原简历 + 分析建议，产出结构化的优化简历（全中文、量化成果、不编造）。
4. **反思**：让模型对照 JD 给优化稿打分，不达标就带着反馈**自主再改一轮**（最多 3 轮）。
5. **渲染**：把结构化数据填进双栏模板，输出精美 HTML。

## 二、架构

```
inputs/jd.txt ─┐
               ├─ extractor.extract_text ──► 纯文本
inputs/简历.* ─┘

  纯文本 ──► analyzer.analyze ──► 分析(评分/差距/建议)
                                     │
                                     ▼
              ┌──────── reflection_loop（Reflexion 反思循环）────────┐
              │  generator.generate ──► 简历结构 ──► evaluator.evaluate │
              │        ▲                                    │ 分数        │
              │        └──── 不达标：带 feedback 再生成 ◄─────┘            │
              └──────────────── 达标 / 到达最大轮次 ────────────────────┘
                                     │
                                     ▼
                        renderer.render ──► output/优化简历.html
```

| 文件 | 职责 |
|------|------|
| `config.py` | 读取 `.env` 配置 |
| `extractor.py` | 文本提取（txt 直读 / pdf 用 pdfplumber） |
| `llm_client.py` | 调模型 + **json_repair 健壮解析**（核心） |
| `prompts.py` | 三套中文提示词（分析 / 生成 / 评估） |
| `analyzer.py` | 第一步：分析 |
| `generator.py` | 第二步：生成简历结构 |
| `evaluator.py` | 反思：给简历打分 |
| `agent.py` | 编排 + **反思循环**（Agent 核心） |
| `renderer.py` + `template.html` | 渲染双栏 HTML |
| `main.py` | 命令行入口 |

**贯穿全程的统一简历数据结构**（generator 输出 = evaluator 输入 = renderer 消费，字段必须一致）：

```python
{
  "name", "gender_age",
  "contact": {"电话", "微信", "邮箱"},
  "job_intent": {"求职意向", "期望薪资", "期望城市"},
  "certificates": [...], "advantages": [...],
  "work":      [{"org", "role", "date", "bullets": [...]}],
  "projects":  [{"name", "role", "date", "tech", "bullets": [...]}],
  "education": [{"school", "degree", "major", "date", "bullets": [...]}]
}
```

## 三、四个关键设计决策（面试要点）

1. **命令行 + 生成 HTML，不做网页前端** —— 出错点最少、2 天能做完、好演示。
2. **核心拆两步（先分析、再生成）** —— 避免单次输出过长触发 token 截断（Resume-Matcher 实战踩过的坑）。
3. **`json_repair` 兜底解析** —— LLM 中文输出常产非法 JSON（未转义引号等），严格 `json.loads` 会崩；先严格解析，失败再用 `json_repair` 修复，配合重试。这是健壮性的核心。
4. **Reflexion 反思循环** —— 生成后让模型对照 JD 自评分，不达标带反馈自主迭代（阈值 85、最多 3 轮，返回历史最佳）。这是本项目区别于「普通 LLM 流水线」的关键，也是简历最大亮点。

## 四、快速开始

```bash
# 1. 安装依赖（国内网络建议用阿里云镜像）
pip install -i https://mirrors.aliyun.com/pypi/simple -r requirements.txt

# 2. 配置 API：复制 .env.example 为 .env 并填入你的真实值
#    LLM_MODEL / LLM_API_KEY / LLM_API_BASE / LLM_PROVIDER

# 3. 准备输入
#    inputs/jd.txt      —— 目标岗位描述
#    inputs/简历.pdf     —— 你的简历（或 inputs/简历.txt）

# 4. 运行
python main.py
# 终端打印分析 JSON 与最终匹配度；output/优化简历.html 生成，浏览器打开即精美双栏简历。

# 5. 导出 PDF（可选）
python to_pdf.py          # 自动调用本机 Edge/Chrome 无头模式，生成 output/优化简历.pdf
```

> **头像**：把证件照放到 `inputs/头像.jpg`，会自动以 base64 内嵌进简历左上角（导出 PDF 也不丢图）；不放则自动留空。
>
> **导出 PDF 的两种方式**：
> 1. `python to_pdf.py`（推荐）——用 Chromium 内核打印，最忠实还原样式，Windows 自带 Edge 无需额外安装。
> 2. 手动——浏览器打开 HTML → `Ctrl+P` → 目标选「另存为 PDF」→ 边距选「无」、**勾选「背景图形」**（否则粉蓝背景会丢），保存。

## 五、测试

```bash
pytest -v      # 11 passed
```

测试策略：`config` / `extractor` / `renderer` 走真实逻辑；`llm_client` 只测**健壮 JSON 解析**（不真调 API）；`agent` 用注入的假 `generate_fn` / `evaluate_fn` 验证**反思循环的控制逻辑**（达标即停、不达标不超过最大轮次）——不烧 token、稳定可复现。

## 六、技术栈

Python 3.10+ · litellm（调模型）· json-repair（健壮解析）· pdfplumber（PDF 提取）· python-dotenv（配置）· pytest（测试）
