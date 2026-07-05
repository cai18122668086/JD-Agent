# JD-Agent 项目交接文档（第三版）

> **用途**：在新对话窗口把本文件发给 AI，即可无缝继续。
> **最后更新**：2026-07-05
> **版本脉络**：
> - `交接文档.md`（第一版）：记录到「计划已写、尚未编码」
> - `JD-Agent交接文档-v2.md`（第二版）：记录到「核心完整可用、双平台开源、正在规划第二轮升级」
> - **本版（第三版）**：记录到「**FastAPI + RAG + Docker 三大升级全部完成、真实验证跑通、双平台已推送**」

---

## 一、一句话背景

我（蔡钰慧，珠海科技学院通信工程本科在读 2023-2027，会调 API 但不擅长写代码）要在最短时间做出可写进简历、面试能讲透的 AI Agent 项目，去面试 **Python AI 算法/Agent 方向实习生**。主战场是 **Agent/RAG 赛道**。

## 二、项目是什么

**JD-Agent**：中文简历智能优化 Agent。原始形态是命令行工具 → 读 JD 和简历（txt/pdf）→ AI 分析匹配差距 → 生成优化简历 → **反思循环（Reflexion）自评迭代** → 渲染精美双栏 HTML（带头像，可一键导出 PDF）。

**第二轮升级后**新增：**FastAPI HTTP 接口层** + **RAG 检索增强问答** + **Docker 容器化**，用来覆盖 Agent/RAG 实习岗的关键词缺口。

---

## 三、当前进度：三大升级 100% 完成 ✅

### 总体状态速览

```
核心功能：完整可用 ✅ | 已开源 GitHub+Gitee ✅
第二轮升级：FastAPI ✅ + RAG ✅ + Docker ✅ 全部完成并真实验证
测试：30 个 pytest 全部通过 ✅（原 16 + 新增 14）
端到端真跑：RAG 全链路（硅基流动 embedding + Claude 生成）跑通 ✅
Docker：真 build 成功、容器内 /health /optimize /ask 全部正常 ✅
双平台：GitHub + Gitee 均已同步到最新 commit 0f2cacc ✅
工作区：干净，无未提交改动
```

### 升级 1：FastAPI 接口层 ✅

- 新增 `api.py`：用 FastAPI + Pydantic 把 `run_agent` 包成 HTTP 接口，**未改动任何现有业务逻辑**。
- 三个接口：
  - `GET /health` —— 健康检查
  - `POST /optimize` —— body `{"jd","resume"}`，跑分析 + 反思循环
  - `POST /ask` —— body `{"jd","resume","question"}`，RAG 检索增强问答
- 测试 `tests/test_api.py`（5 个）：TestClient 进程内测试，mock 掉业务逻辑，不真调 LLM。

### 升级 2：RAG 模块 ✅（LangChain 搭骨架，手写编排）

- 新增 `rag/` 包，五个文件各司其职：
  - `rag/splitter.py` —— `split_text()`：LangChain `RecursiveCharacterTextSplitter` 按中文标点切块
  - `rag/embeddings.py` —— `get_embeddings()`：连硅基流动的 embedding 客户端
  - `rag/store.py` —— `build_index()` + `retrieve()`：FAISS 建索引 + top-k 检索
  - `rag/qa.py` —— `ask()`：问答编排（建索引→检索→拼 prompt→调 LLM），依赖注入风格与 `agent.reflection_loop` 一致，可离线单测
  - `rag/__init__.py` —— 包出口，re-export `ask/build_index/retrieve/split_text`
- 测试：`test_rag_splitter.py`（3）+ `test_rag_store.py`（3，含缺 key 抛错 + 假向量检索排序）+ `test_rag_qa.py`（1，注入假函数测编排）。
- **端到端真跑已验证**：用真实硅基流动 embedding + 真实 Claude 跑通，检索命中相关片段、答案基于片段生成（非瞎编）。

### 升级 3：Docker 容器化 ✅

- 新增 `Dockerfile`（`python:3.10-slim`，阿里云镜像装依赖，uvicorn 入口）+ `.dockerignore`（排除 `.env`/`inputs`/缓存/测试/文档）。
- **真 build 成功**：镜像 `jd-agent:latest`，832MB。
- **真 run 验证**：容器内 `/health` 返回 ok、`/optimize` 参数校验 422、`/ask` 返回 200 且 RAG 全链路跑通。
- **安全校验通过**：镜像里确认无 `.env`（密钥不泄漏），运行时用 `--env-file .env` 注入。

---

## 四、完整文件清单（都在 `D:\ClaudeCode\JD-Agent\`）

### 核心（第一轮，未改动）
| 文件 | 职责 |
|------|------|
| `config.py` | 读 .env 配置（**本轮追加了 3 个 embedding 字段**） |
| `extractor.py` | 文本提取（txt/pdf） |
| `llm_client.py` | 调模型 + json_repair 健壮解析 + `_full_model()` 拼 provider 前缀（**本轮追加了 `complete_text()`**） |
| `prompts.py` | 三套中文提示词 |
| `analyzer.py` / `generator.py` / `evaluator.py` | 分析 / 生成 / 评估三步 |
| `agent.py` | 编排 + `reflection_loop` 反思循环（**Agent 核心**） |
| `renderer.py` + `template.html` | 渲染双栏 HTML，头像 base64 内嵌 |
| `to_pdf.py` | 一键 HTML→PDF（调本机 Edge/Chrome 无头） |
| `main.py` | 命令行入口 |

### 第二轮升级新增文件
| 文件 | 职责 |
|------|------|
| `api.py` | FastAPI 接口层（/health、/optimize、/ask） |
| `rag/splitter.py` | 切块 |
| `rag/embeddings.py` | 硅基流动 embedding 客户端 |
| `rag/store.py` | FAISS 建索引 + 检索 |
| `rag/qa.py` | RAG 问答编排 |
| `rag/__init__.py` | RAG 包出口 |
| `Dockerfile` | 容器化定义 |
| `.dockerignore` | 镜像排除规则 |

### 测试（`tests/`，共 30 个用例全过）
| 文件 | 用例数 |
|------|------|
| `test_agent.py` | 2 |
| `test_config.py` | 3 |
| `test_extractor.py` | 3 |
| `test_llm_client.py` | 7 |
| `test_renderer.py` | 3 |
| `test_api.py` | 5 |
| `test_rag_splitter.py` | 3 |
| `test_rag_store.py` | 3 |
| `test_rag_qa.py` | 1 |

### 文档（`docs/`）
- `docs/superpowers/specs/2026-07-05-jd-agent-upgrades-design.md` —— **本轮设计文档**
- `docs/superpowers/plans/2026-07-05-jd-agent-upgrades.md` —— **本轮实现计划（15 任务 TDD）**
- `docs/面试问题与技术框架.md`、`docs/面试准备.md`、`docs/Gitee推送指南.md` —— 第一轮的面试与推送文档
- 早期 specs/plans 若干（第一轮遗留）

---

## 五、三个关键决策（已定死，别再纠结）

1. **RAG 实现方式 = 折中：LangChain 搭骨架，手写编排逻辑**。用户面算法岗要「懂原理」，所以用 LangChain 的切块器/embedding 封装/FAISS，但问答编排 `ask` 是手写的，每步能讲透。**不搞 Dify**（自研更值钱）。
2. **Docker = 本机已装（Docker Desktop 29.5.2 + WSL2），能真 build 真跑**。已真实验证。
3. **Embedding = 硅基流动 SiliconFlow 的 `BAAI/bge-m3`**（OpenAI 兼容，1024 维）。原因：用户原第三方中转站只提供 Claude chat、不提供 embedding（Anthropic 官方也无 embedding）。**chat 和 embedding 用两个不同 provider，通过统一 OpenAI 兼容接口接入**——这本身是面试亮点。

---

## 六、面试亮点（含本轮新增，用户要能讲透）

### 第一轮三大亮点（保留）
1. **两步拆分（先分析再生成）** = 防单次输出过长触发 token 截断
2. **json_repair 兜底解析** = LLM 中文常产非法 JSON，严格解析优先 + json_repair 兜底 + 重试
3. **Reflexion 反思循环** = 生成→自评→不达标带反馈自主迭代（阈值 85、最多 3 轮、返回历史最佳），这是「Agent 自主性」所在

### 第二轮新增亮点
4. **RAG 检索增强** = 不把整篇塞给模型，而是切块→向量化→FAISS 检索最相关片段→只喂相关段落。又准又省 token。能画出完整数据流。
5. **chat/embedding 双 provider 解耦** = Anthropic 无 embedding，所以检索层解耦到独立 provider（硅基流动），通过统一 OpenAI 兼容接口接入。体现「Agent 系统里 chat 和 retrieval 是可独立替换的组件」。
6. **接口层与业务层解耦** = api.py 只 import 现有逻辑，业务逻辑不知道自己被命令行还是 HTTP 调用。
7. **容器化并验证运行** = 真 build 真 run，`.env` 不进镜像、运行时注入，镜像可安全分发。

### 排障类素材（真实经历，比「配好了 API」值钱）
- **embedding 接口排障**：裸 curl 调硅基流动报「参数无效 20015」，但账户正常（免费/付费聊天都能调）。通过分别测试免费/付费模型定位到是接口格式而非额度问题，最终用 langchain 的 OpenAI 兼容封装跑通。
- **Docker 网络排障**：容器 build 拉基础镜像失败，通过 `docker info` 和 daemon 配置定位到 Docker Desktop 代理指向失效端口，改成可用代理后 build 通过。

---

## 七、关键环境约束（重要，别踩坑）

1. **项目目录**：`D:\ClaudeCode\JD-Agent`（AI 运行环境只允许在此工作目录内操作）。
2. **Shell 是 Windows Git Bash**（不是 PowerShell）。
3. **装依赖用阿里云镜像 + 加超时**：`/d/Python310/python -m pip install --timeout 120 --retries 8 -i https://mirrors.aliyun.com/pypi/simple <包>`。官方源和清华源会超时。
4. **Python**：本机 `/d/Python310/python`（3.10.11）。已装全部依赖（litellm、json-repair、pdfplumber、python-dotenv、pytest、fastapi、uvicorn、httpx、langchain 全家桶、faiss-cpu）。**注意装的是 LangChain 1.x 新架构**，`langchain-community` 已 sunset（有 DeprecationWarning，无害）。
5. **控制台是 GBK 编码**：跑 Python 打印 emoji/中文/特殊符号会 `UnicodeEncodeError`。**所有 python/pytest 命令前必须加前缀** `PYTHONIOENCODING=utf-8 PYTHONUTF8=1`。
6. **git 提交**：每次 commit 有 `LF will be replaced by CRLF` 警告，Windows 正常现象，无害。
7. **API 配置（`.env`，已配好真实值，不进 git）**：
   - Claude（生成）：`LLM_API_KEY`（第三方 OpenAI 兼容中转站，base=`http://152.53.167.84:3009/v1`，model=`claude-sonnet-4-6`，provider=`openai`）。代理偶尔 502/空返回，重试即可（已内置重试）。
   - Embedding（检索）：`EMBEDDING_API_KEY`（硅基流动，base=`https://api.siliconflow.cn/v1`，model=`BAAI/bge-m3`）。
   - **两个 key 各管各的，不冲突。**

### 硅基流动的两个坑（会复现，务必知道）
- **裸 curl 调 `/embeddings` 报 `code 20015 参数无效`，但代码路径正常**。判断 embedding 可用性要用 langchain 路径（`OpenAIEmbeddings`），不要用裸 curl。构造时必须带 `check_embedding_ctx_length=False`（bge-m3 非 OpenAI 官方模型，要关掉 tiktoken 长度检查）。
- **`user/info` 的 balance 字段一直显示 0，但账户实际有优惠券额度、能调用**。别被 balance=0 误导。

### Docker 的坑（本机特有，会复现）
- **Docker Desktop 手动代理曾指向失效端口 6666**，已改成可用的 `127.0.0.1:7892`（配置文件 `C:\Users\蔡钰慧\AppData\Roaming\Docker\settings-store.json`，已备份 `.bak-jdagent`）。若 build 又拉不到镜像，检查这个代理。
- **改代理后要彻底重启 Docker**：杀 Docker Desktop/com.docker.backend 进程 → `wsl --shutdown` → 重启 Docker Desktop（别只杀进程快速重启，会多实例打架起不来）。
- **从宿主机 curl 容器映射端口时，POST 请求（如 /ask）会被本机代理干扰返回 `Not Found`**（GET /health 能过）。验证容器内应用是否正常，要用 `docker exec 容器 python -c "用 TestClient 直测"`（走容器内部绕开宿主机代理），这才权威。

---

## 八、常用命令速查

```bash
# 跑全量测试（30 passed）
cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest -q

# 起 FastAPI 服务
cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m uvicorn api:app --port 8000

# RAG 端到端真跑（命令行直接调 ask）
PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -c "from rag import ask; print(ask('JD文本','简历文本','匹配吗？')['answer'])"

# Docker build + run
docker build -t jd-agent:latest .
docker run -d -p 8000:8000 --env-file .env jd-agent:latest
# 验证容器内应用（绕开宿主机代理）：
docker exec <容器名> python -c "from fastapi.testclient import TestClient; import api; print(TestClient(api.app).get('/health').json())"

# 推送双平台
git push origin master && git push github master
```

---

## 九、已双平台开源（隐私已确认安全）

- **GitHub**: https://github.com/cai18122668086/JD-Agent （remote 名 `github`）
- **Gitee**: https://gitee.com/cai-yuhuibb/jd-agent （remote 名 `origin`）
- 分支 `master`，最新 commit **`0f2cacc`**，两平台已同步。
- **已三重安全复核**：`.env`（含 Claude + 硅基流动真实 key）、`inputs/`（头像/简历/jd）全部被 `.gitignore` 忽略；`.dockerignore` 也排除了它们，镜像内无密钥。

---

## 十、下一步可选方向（尚未开始，供参考）

三大升级已全部完成，简历关键词（FastAPI/Docker/RAG/向量库/LangChain）已覆盖。若还想加分，可选（非必需）：

1. **面试话术更新**：把本轮 RAG/Docker/排障素材补进 `docs/面试准备.md`（目前该文档只覆盖第一轮）。
2. **RAG 增强**：目前 `/ask` 是无状态（每次请求带文档现建索引）。若想讲「持久化知识库」，可加索引落盘/复用（属新范围，需新走一遍设计→计划）。
3. **简历/GitHub 展示优化**：README 已含三升级用法；可考虑加一张架构图或 API 调用截图。
4. **岗位投递**：主投岗3（私募·RAG/Agent）、岗5（二进一·Agent架构）、岗6（欧派·家居AI）、岗7（文基·RAG&Agent，门槛最高、必须交 Github）；保底岗4（江门国企）。战略放弃岗1（工业图像/CNN）、岗2（大模型训练/需硕士）。

---

## 十一、新窗口如何继续（把这句话对新 AI 说）

> 「请读取 `D:\ClaudeCode\JD-Agent\JD-Agent交接文档-v3.md`。JD-Agent 的 FastAPI + RAG + Docker 三大升级已全部完成、真实验证跑通、双平台已推送（30 测试全绿）。环境约束和几个会复现的坑（硅基流动 embedding、Docker 代理、GBK 编码）见第七节。接下来我想做的是：______（在此说明新需求，比如更新面试话术 / 加新功能 / 优化展示）。若是新功能，请先跟我聊清计划再动手，不要直接写代码。」

---

## 十二、项目当前状态速览（一屏）

```
状态：核心完整 ✅ | FastAPI ✅ | RAG ✅ | Docker ✅ | 30 测试全绿 ✅
      端到端真跑成功 ✅ | Docker 真 build 真 run ✅ | 双平台已推送 ✅
最新 commit：0f2cacc（master，GitHub + Gitee 同步）
Docker 镜像：jd-agent:latest（832MB，已验证可运行）
关键坑：GBK 编码要加 UTF-8 前缀 | 硅基流动裸 curl 报 20015 但代码可通
       Docker 代理已从 6666 改 7892 | 宿主机 curl 容器 POST 会被代理拦
下一步：无强制项；可选更新面试话术 / 加功能 / 优化展示 / 投递岗位
```
