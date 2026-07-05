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

## 四、快速开始（新手完整教程）

### 前置要求
- Python 3.10 或以上（`python --version` 检查）
- 一个可用的大模型 API（OpenAI / Anthropic 官方，或第三方兼容中转站）

### 第 1 步：获取代码 & 安装依赖
```bash
git clone https://gitee.com/<你的用户名>/jd-agent.git
cd jd-agent
# 国内网络建议用阿里云镜像，否则易超时
pip install -i https://mirrors.aliyun.com/pypi/simple -r requirements.txt
```

### 第 2 步：配置 API（关键）
把 `.env.example` 复制成 `.env`，填入你自己的值：
```bash
# Windows PowerShell
Copy-Item .env.example .env
# macOS / Linux
cp .env.example .env
```
然后编辑 `.env`：
```ini
LLM_MODEL=claude-sonnet-4-6          # 填你的 API 支持的模型名
LLM_API_KEY=sk-你的真实密钥           # ← 必填
LLM_API_BASE=https://你的代理地址/v1  # 官方 API 可留空
LLM_PROVIDER=openai                  # 中转站是 OpenAI 兼容就填 openai；Anthropic 官方填 anthropic
```
> ⚠️ `.env` 已被 `.gitignore` 忽略，**密钥不会被提交**，放心填。

### 第 3 步：准备输入
- `inputs/jd.txt` —— 贴入目标岗位的招聘要求（岗位职责 + 任职要求）
- `inputs/简历.txt` 或 `inputs/简历.pdf` —— 你的简历（扫描件 PDF 提不到字，请用 txt）
- `inputs/头像.jpg` —— （可选）证件照，会自动嵌入简历左上角

### 第 4 步：运行
```bash
python main.py
# 终端打印分析 JSON 与最终匹配度；output/优化简历.html 生成，浏览器打开即精美双栏简历。
```

### 第 5 步：导出 PDF（可选）
```bash
python to_pdf.py          # 自动调用本机 Edge/Chrome 无头模式，生成 output/优化简历.pdf
```

> **头像**：把证件照放到 `inputs/头像.jpg`，会自动以 base64 内嵌进简历左上角（导出 PDF 也不丢图）；不放则自动留空。
>
> **导出 PDF 的两种方式**：
> 1. `python to_pdf.py`（推荐）——用 Chromium 内核打印，最忠实还原样式，Windows 自带 Edge 无需额外安装。
> 2. 手动——浏览器打开 HTML → `Ctrl+P` → 目标选「另存为 PDF」→ 边距选「无」、**勾选「背景图形」**（否则粉蓝背景会丢），保存。

## 五、测试

```bash
pytest -v      # 30 passed
```

测试策略：`config` / `extractor` / `renderer` 走真实逻辑；`llm_client` 只测**健壮 JSON 解析**（不真调 API）；`agent` 用注入的假 `generate_fn` / `evaluate_fn` 验证**反思循环的控制逻辑**（达标即停、不达标不超过最大轮次）——不烧 token、稳定可复现。

第二轮升级的测试同样离线可复现：`api`（FastAPI TestClient 进程内测，mock 掉业务逻辑，不真调 LLM）；`rag_splitter`（切块纯函数）；`rag_store`（注入继承 `Embeddings` 基类的假向量，验证 FAISS 建索引与检索排序）；`rag_qa`（注入假 `build_fn`/`retrieve_fn`/`llm_fn` 验证问答编排）。

## 六、常见问题（FAQ）

- **报错 `未配置 LLM_API_KEY`** → 没建 `.env` 或没填 key。按第 2 步操作。
- **报错 `model not found` / 404** → `.env` 里 `LLM_MODEL` 不是你的 API 支持的模型名，换成后台列出的准确名字。
- **中转站是 OpenAI 兼容的，模型名要加前缀吗？** → 不用手动加。把 `LLM_PROVIDER=openai`，代码会自动拼成 `openai/模型名`。
- **代理偶尔 502 / 超时** → 已内置重试（默认 3 次尝试），重试即可；持续失败检查 `LLM_API_BASE`。
- **PDF 背景色丢了** → 若用手动 `Ctrl+P`，记得勾「背景图形」；或直接用 `python to_pdf.py`。
- **PDF 是扫描件，提取不到文字** → 改用 `inputs/简历.txt` 手动整理文本。

## 七、技术栈

Python 3.10+ · litellm（调模型）· json-repair（健壮解析）· pdfplumber（PDF 提取）· python-dotenv（配置）· PyMuPDF（PDF 渲染）· pytest（测试）

**第二轮升级新增：** FastAPI + Pydantic（HTTP 接口层）· uvicorn（ASGI 服务器）· LangChain（text-splitters 切块 / openai embedding 封装 / community 向量库）· FAISS（向量检索）· 硅基流动 `BAAI/bge-m3`（embedding）· Docker（容器化）

## 八、项目文档

- `docs/面试问题与技术框架.md` —— 技术框架总览 + 面试问题清单（按主题分类）
- `docs/面试准备.md` —— 面试话术、三大亮点、模拟问答
- `docs/superpowers/specs/` —— 设计文档
- `docs/superpowers/plans/` —— 实现计划

## 九、目录结构

```
JD-Agent/
├── config.py          # 配置读取
├── extractor.py       # 文本提取（txt/pdf）
├── llm_client.py      # 调模型 + json_repair 健壮解析（核心）
├── prompts.py         # 中文提示词模板
├── analyzer.py        # 第一步：分析
├── generator.py       # 第二步：生成简历结构
├── evaluator.py       # 反思：自评分
├── agent.py           # 编排 + 反思循环（Agent 核心）
├── renderer.py        # 渲染 HTML
├── template.html      # 双栏简历模板
├── to_pdf.py          # 一键 HTML→PDF
├── main.py            # 命令行入口
├── api.py             # FastAPI 接口层（/health、/optimize、/ask）
├── rag/               # RAG 包：splitter 切块 / embeddings 向量化 / store 建索引检索 / qa 问答编排
├── Dockerfile         # 容器化定义（python:3.10-slim + uvicorn 入口）
├── .dockerignore      # 镜像排除规则（.env / inputs / 缓存 / 测试 / 文档）
├── requirements.txt   # 依赖
├── .env.example       # 配置模板（复制为 .env 填真实值）
├── inputs/            # 放 jd.txt / 简历 / 头像（内容不进 git）
├── output/            # 生成的简历（不进 git）
└── tests/             # 单元测试（30 passed）
```

## 十、第二轮升级：FastAPI + RAG + Docker

在核心功能（命令行 + 反思循环）之上追加三个升级，覆盖 Agent/RAG 岗位关键词。**现有核心逻辑零改动**，全部为叠加的新文件。

### 1. HTTP 接口层（FastAPI）

把 `run_agent` 包成 HTTP 接口，Pydantic 自动校验参数：

```bash
PYTHONIOENCODING=utf-8 PYTHONUTF8=1 python -m uvicorn api:app --port 8000
```

- `GET  /health` —— 健康检查
- `POST /optimize` —— body: `{"jd": "...", "resume": "..."}`，跑分析 + 反思循环
- `POST /ask` —— body: `{"jd": "...", "resume": "...", "question": "..."}`，RAG 检索增强问答

### 2. RAG 检索增强问答

把 JD 与简历切块 → 硅基流动 `bge-m3` 向量化 → FAISS 向量库检索最相关片段 → 交给 Claude 依据片段回答。相比把整篇塞给模型，检索只喂最相关段落，更准也更省 token。

需在 `.env` 配 `EMBEDDING_API_KEY`（[siliconflow.cn](https://siliconflow.cn) 免费注册并实名认证）。RAG 模块在 `rag/` 包：`splitter`（切块）/ `embeddings`（向量化）/ `store`（建索引+检索）/ `qa`（问答编排）。

### 3. Docker 容器化

```bash
docker build -t jd-agent:latest .
docker run -d -p 8000:8000 --env-file .env jd-agent:latest   # 运行时用 --env-file 注入 key
```

> `.env` 不打进镜像（见 `.dockerignore`），密钥仅在运行时通过 `--env-file` 注入，保证镜像可安全分发。

## 十一、许可与声明

本项目为个人学习作品。使用时请填入自己的 API 密钥；`.env` 及个人简历、照片均不纳入版本管理。
