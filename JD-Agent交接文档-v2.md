# JD-Agent 项目交接文档（第二版）

> **用途**：在新对话窗口把本文件发给 AI，即可无缝继续。
> **最后更新**：2026-07-04
> **上一版**：`交接文档.md`（第一版，记录到「计划已写、尚未编码」）；本版记录到「项目已完整可用、已双平台开源、正在规划第二轮升级」。

---

## 一、一句话背景

我（蔡钰慧，珠海科技学院通信工程本科在读 2023-2027，会调 API 但不擅长写代码）要在最短时间做出可写进简历、面试能讲透的 AI Agent 项目，去面试 **Python AI 算法/Agent 方向实习生**。

## 二、项目是什么

**JD-Agent**：中文简历智能优化 Agent。命令行运行 → 读 JD 和简历（txt/pdf）→ AI 分析匹配差距 → 生成优化简历 → **反思循环（Reflexion）自评迭代** → 渲染精美双栏 HTML（带头像，可一键导出 PDF）。

灵感来自 Resume-Matcher，做成聚焦的极简自研版，**额外加了反思循环**（原项目没有）以体现 Agent 自主性。

---

## 三、当前进度（已 100% 完成的部分）

### ✅ 核心功能全部实现并测试通过
- 12 个任务全部按计划完成，**16 个 pytest 全部通过**
- 已**端到端真跑成功**（用户真实 API + 真实 JD/简历）：初始匹配度 41 → 反思 3 轮（72→68→63）→ 返回历史最佳 72，生成了 HTML
- 真跑时 **json_repair 兜底和空返回重试都实际触发并救场了**（这是面试的真实素材）

### ✅ 文件清单（都在 `D:\ClaudeCode\JD-Agent\`）
| 文件 | 职责 |
|------|------|
| `config.py` | 读 .env 配置 |
| `extractor.py` | 文本提取（txt/pdf） |
| `llm_client.py` | 调模型 + json_repair 健壮解析（**核心**）+ `_full_model()` 自动拼 provider 前缀 |
| `prompts.py` | 三套中文提示词 |
| `analyzer.py` / `generator.py` / `evaluator.py` | 分析 / 生成 / 评估三步 |
| `agent.py` | 编排 + `reflection_loop` 反思循环（**Agent 核心**） |
| `renderer.py` + `template.html` | 渲染双栏 HTML，支持头像 base64 内嵌 |
| `to_pdf.py` | 一键 HTML→PDF（调本机 Edge/Chrome 无头模式） |
| `main.py` | 命令行入口 |
| `tests/` | 单元测试（16 passed） |

### ✅ 已做的增强（第一轮之后追加）
1. **provider 前缀自动拼接**：用户中转站是 **OpenAI 兼容**的，`llm_client._full_model()` 会根据 `.env` 里 `LLM_PROVIDER=openai` 自动把模型名拼成 `openai/claude-sonnet-4-6`。**这个已解决，别再改。**
2. **头像功能**：`renderer.render(struct, out, avatar_path=)` 把 `inputs/头像.jpg` 读成 base64 内嵌（导出 PDF 不丢图）。模板已加圆角头像位 + 打印友好样式（`print-color-adjust:exact`、`@page A4`、`break-inside:avoid`）。
3. **一键 PDF**：`to_pdf.py` 已验证在用户电脑上跑通（Edge 无头模式可用）。

### ✅ 文档（都在 `docs/`）
- `docs/面试问题与技术框架.md` —— 技术框架总览 + 面试问题清单（按 A-E 五大主题分类）
- `docs/面试准备.md` —— 面试话术、三大亮点、一分钟自述、模拟问答
- `docs/Gitee推送指南.md` —— 推送保姆级步骤
- `docs/superpowers/specs/` 和 `plans/` —— 设计文档和实现计划
- `README.md` —— 已完善（新手完整教程 + FAQ + 目录结构 + 文档索引）

### ✅ 已双平台开源（隐私已确认安全）
- **GitHub**: https://github.com/cai18122668086/JD-Agent （remote 名 `github`）
- **Gitee**: https://gitee.com/cai-yuhuibb/jd-agent （remote 名 `origin`）
- 分支 `master`，31 个文件
- **已三重安全复核**：`.env`（真实 key）、`inputs/头像.jpg`、简历、jd.txt 全部被 `.gitignore` 忽略，**远端确认无任何真实密钥**
- 更新代码后同步两平台：`git push origin master` + `git push github master`

---

## 四、三大面试亮点（用户要能讲透的核心）

1. **两步拆分（先分析再生成）** = 防单次输出过长触发 token 截断
2. **json_repair 兜底解析** = LLM 中文常产非法 JSON，严格解析优先 + json_repair 兜底 + 重试，健壮性收敛在 `llm_client` 一处
3. **Reflexion 反思循环** = 生成→自评→不达标带反馈自主迭代（阈值 85、最多 3 轮、**返回历史最佳**），这是「Agent 自主性」所在

**「为什么没有对话功能」的标准答法**：不是做不到，是有意不做。简历优化是任务型场景，自主性放在反思循环（决策权在 Agent）比放在对话（决策权在人）更强。它是「自主反思型 Agent」不是「对话型 Agent」。会加的话可做成「人在回路」的交互式反思，`feedback` 参数早留了口子。

---

## 五、下一步计划（★正在这里，尚未开始）

### 目标岗位分析（用户提供了 7 个 AI 实习岗）
- **主战场 = Agent/RAG 赛道**：岗3（私募·RAG/Agent）、岗5（二进一·Agent架构）、岗6（欧派·家居AI）、岗7（文基·RAG&Agent，门槛最高、200-250/天、必须交 Github）
- **保底**：岗4（江门国企，门槛低、每周3天）
- **战略放弃**：岗1（工业图像检测/CNN/C#）、岗2（大模型训练/微调/需硕士）—— 硬门槛不符，2 天补不出，不投

### 岗位关键词缺口对照
| 关键词 | 现状 | 计划 |
|---|---|---|
| Python/Agent/工具调用/LLM应用/Prompt | ✅ JD-Agent 已有 | — |
| **FastAPI 接口** | ❌ | 升级1：给 JD-Agent 加 API 层 |
| **Docker 容器化** | ❌ | 升级2：加 Dockerfile |
| **RAG/向量库/知识库/LangChain** | ❌ | 升级3：加 RAG 模块 |
| PyTorch/微调（岗1/2） | ❌ | 不补，放弃这两岗 |

### 决定：**全部升级都做在 JD-Agent 上，不单独做 Dify**
用户已明确**不搞 Dify**。理由（已和用户达成共识）：算法岗要「懂原理、会写代码」，自研 RAG 比用 Dify 拖拽更值钱。面试若问 Dify，答「我自己实现了 RAG 流程，更想搞懂底层；Dify 是把这套流程产品化」。

### 三个升级方案（已和用户讲过，待其确认决策后动手）
- **升级1：FastAPI 接口层** —— 新增 `api.py`，把 `run_agent` 包成 HTTP 接口，Pydantic 校验。不动现有逻辑。约半天。
- **升级2：Dockerfile 容器化** —— 新增 `Dockerfile`+`.dockerignore`。约半天。
- **升级3：RAG 模块** —— 新增 `rag/`，把简历/JD 切块→向量化→存向量库→检索→生成问答。最高频关键词。约1天。

### ⚠️ 动手前必须先和用户敲定的 3 个决策（当前卡在这里）
1. **RAG 用 LangChain 还是手写？** AI 建议：手写核心 + 简历注明「理解 LangChain 原理」，或折中用 LangChain 但搞懂每步。**用户还没回答。**
2. **本机装了 Docker 吗 / 愿意装吗？** 装了能真 build 测试；不装则 Dockerfile 照写但标注未实机验证。**用户还没回答。**
3. **embedding 用什么？** 用户中转站是否支持 embedding 接口未知；不支持则用本地轻量模型（需多装库）。**用户需确认或默认本地兜底。**

**新窗口接手第一件事：不要直接写代码，先请用户回答上面 3 个决策，方案定死再动手。**

---

## 六、关键环境约束（重要，别踩坑）

1. **项目目录**：必须在 `D:\ClaudeCode\JD-Agent`（AI 运行环境只允许在此工作目录内操作）。做完可整个复制到别处。
2. **Shell 是 Windows Git Bash**（不是 PowerShell）。计划文档里的 PowerShell 命令要换成 bash 等价写法。
3. **装依赖用阿里云镜像 + 加超时**：`pip install --timeout 120 --retries 8 -i https://mirrors.aliyun.com/pypi/simple <包>`。官方源和清华源会超时；阿里云也偶尔超时，必须加 `--timeout/--retries`。
4. **Python**：本机 `/d/Python310/python`（3.10.11）。已装：litellm、json-repair、pdfplumber、python-dotenv、pytest、pymupdf。
5. **API**：第三方 **OpenAI 兼容**中转站（litellm 可调）。`.env` 已配好真实值（key 末4位 6928，base=`http://152.53.167.84:3009/v1`，model=`claude-sonnet-4-6`，provider=`openai`）。**代理偶尔 502/空返回，重试即可**（已内置重试）。
6. **控制台是 GBK 编码**：Python 打印 emoji/特殊符号会 `UnicodeEncodeError`。运行脚本时加 `PYTHONIOENCODING=utf-8 PYTHONUTF8=1` 前缀。
7. **git 提交**：每次 commit 会有 `LF will be replaced by CRLF` 警告，是 Windows 正常现象，无害。

---

## 七、用户的诉求（对协作 AI 的期望）

- 代码可以 AI 写，但**每个模块要讲清「在干嘛、为什么这么设计」**，因为要在面试里答得上。
- 关键决策要重点帮理解，这些是面试亮点。
- **先聊清计划、达成一致再动手，不要直接生成代码。**
- 目标始终是：**让项目能写进简历、面试能讲透、够到目标岗位**。

---

## 八、新窗口如何继续（把这句话对新 AI 说）

> 「请读取 `D:\ClaudeCode\JD-Agent\JD-Agent交接文档-v2.md`（或本文件所在路径），我们要在 JD-Agent 上加 FastAPI + Docker + RAG 三个升级，让它覆盖 Agent/RAG 实习岗的关键词。**先别写代码**，先跟我确认交接文档第五节列的 3 个决策（RAG 用不用 LangChain、我有没有 Docker、embedding 用什么），定死方案再动手。环境约束见第六节。」

---

## 九、项目当前状态速览

```
状态：核心完整可用 ✅ | 已开源 GitHub+Gitee ✅ | 16 测试通过 ✅ | 端到端真跑成功 ✅
下一步：加 FastAPI + Docker + RAG（未开始，卡在 3 个决策待用户确认）
战略：聚焦 Agent/RAG 赛道（岗3/5/6/7），放弃工业/训练岗（岗1/2），不搞 Dify
```
