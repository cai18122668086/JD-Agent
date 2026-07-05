# JD-Agent 第二轮升级设计文档：FastAPI + RAG + Docker

> **日期**：2026-07-05
> **状态**：设计已与用户确认，待审查后进入实现计划
> **目标**：让 JD-Agent 覆盖 Agent/RAG 实习岗（岗3/5/6/7）的关键词缺口——FastAPI 接口、Docker 容器化、RAG/向量库
> **最高原则**：现有 12 个文件 + 16 个 pytest 一行不动。三个升级全部是"叠新文件"，不碰已跑通的核心（反思循环、json_repair 兜底、provider 前缀拼接）。

---

## 一、三个前置决策（已定死）

| 决策 | 结论 | 依据 |
|---|---|---|
| **1. RAG 实现方式** | 折中：**LangChain 搭骨架**，但每一步搞懂在干嘛 | 用户选择。算法岗要"懂原理"，不做纯拖拽/纯黑盒 |
| **2. Docker** | **本机已装 Docker 29.5.2 (Desktop)**，能真 build 真跑 | 实测 `docker --version` 通过 |
| **3. Embedding provider** | 中转站不支持 embedding → 用**硅基流动（SiliconFlow）免费 `bge-m3`**，OpenAI 兼容 | 实测：中转站 4 个常见 embedding 模型全返回 "no available channels"，`/models` 拉出的 10 个模型全是 Claude chat 模型（无 embedding）。Anthropic 官方本就不提供 embedding |

**决策 3 的背景（面试点）**：Anthropic 只提供生成模型不提供 embedding，所以 RAG 检索层必须解耦到独立 embedding provider，通过统一 OpenAI 兼容接口接入——体现"chat 和 retrieval 是两个可独立替换的组件"。

**前置待办（用户侧）**：去 siliconflow.cn 注册拿免费 API key。拿到后先发测试请求验证可用，再动手建 RAG（不验证不动工）。

---

## 二、整体架构

现有核心保持不变，三个升级向上叠加：

```
现有核心（不动）：
  main.py → agent.py(反思循环) → analyzer/generator/evaluator → llm_client

叠加：
  升级1  api.py        —— HTTP 接口层，import agent.py，不改业务逻辑
  升级3  rag/          —— 检索增强问答，通过 api.py 暴露 /ask
  升级2  Dockerfile    —— 把整个成品（含 FastAPI 服务）打包成容器
```

**实现顺序**：升级1 FastAPI → 升级3 RAG → 升级2 Docker（Docker 放最后，打包最终成品）。每步独立可测、独立可讲。

**隔离边界**：
- `api.py` 只依赖 `agent.py` 和 `rag/` 的公开函数，不反向侵入。
- `rag/` 是独立包，对外只暴露"建索引"和"问答"两个入口，内部切块/向量化/检索实现可替换。
- Docker 层不改任何代码，只描述如何打包运行。

---

## 三、升级 1：FastAPI 接口层（新增 `api.py`）

**在干嘛**：把只能命令行跑的 `run_agent` 包成 HTTP 接口，`curl`/网页即可调用。

**设计**：
- 新增 `api.py`，用 FastAPI + Pydantic。
- Pydantic 模型定义请求/响应结构，做**自动参数校验**（缺字段/类型错自动 422）。
- 接口：
  - `GET /health` —— 健康检查，返回服务状态。
  - `POST /optimize` —— 请求体含 JD 文本 + 简历文本，返回优化结果（复用 `agent.py` 的 `run_agent`）。
- `api.py` 只 `import` 现有模块，**不改一行业务逻辑**。
- 用 `uvicorn` 启动。

**为什么这么设计（面试点）**：接口层与业务层解耦——业务逻辑不该知道自己被命令行还是 HTTP 调用。这是后端工程基本功。

**测试**：用 FastAPI `TestClient` 写单元测试（`/health` 返回 200、`/optimize` 参数校验、mock `run_agent` 验证调用链），不真调 LLM。

---

## 四、升级 3：RAG 模块（新增 `rag/`，LangChain 搭骨架）

**在干嘛**：简历/JD 切块 → 硅基流动算 embedding → 存本地向量库 → 提问时先"捞"最相关几块 → 再喂 Claude 回答。做成"简历知识库问答"能力。

**设计（用 LangChain 搭骨架，每步搞懂）**：
- 切块：LangChain `TextSplitter`（按字数/段落切，带重叠）。
- 向量化：LangChain `OpenAIEmbeddings`，`base_url` 指向硅基流动、`model=bge-m3`。key 从 `.env` 读（新增 `EMBEDDING_API_KEY` / `EMBEDDING_API_BASE` / `EMBEDDING_MODEL` 字段）。
- 向量库：**默认 FAISS**（纯内存、`pip` 装 `faiss-cpu` 即用、零额外系统依赖），实现阶段若装不动再退 Chroma。
- 检索 + 生成：`Retriever` 捞 top-k 相关块 → 拼进 prompt → 调现有 `llm_client` 让 Claude 回答。
- 对外入口：`rag/` 暴露 `build_index(texts)` 和 `ask(question)` 两个函数。
- 通过 `api.py` 暴露 `POST /ask`：**请求体同时带文档（JD+简历）和问题**，服务内部先 `build_index` 再 `ask`（无状态、一次调用自洽，最适合面试 demo；不做跨请求索引持久化，属非目标）。

**为什么这么设计（面试点）**：RAG 价值是"不把整篇塞给模型，而是精准捞相关段落"——又准、又省 token，避免超长截断与无关干扰。这是目标岗最高频关键词。

**embedding 成本**：硅基流动 `bge-m3` 免费；本项目用量（一份简历+JD 切块 ~5000 tokens）成本可忽略。

**测试**：切块函数纯单元测试；embedding 调用 mock 掉（不真调网络）；检索逻辑用假向量验证 top-k 排序正确。

---

## 五、升级 2：Docker 容器化（新增 `Dockerfile` + `.dockerignore`）

**在干嘛**：把整个项目（含 FastAPI 服务）打包成镜像，任何机器 `docker run` 即起，无需装 Python/配依赖。

**设计**：
- 基础镜像 `python:3.10-slim`。
- 装依赖用**阿里云镜像 + 超时重试**（环境约束）：`pip install --timeout 120 --retries 8 -i https://mirrors.aliyun.com/pypi/simple ...`。
- 拷贝代码，`EXPOSE` 端口，入口 `uvicorn api:app`。
- `.dockerignore` 排除 `.env`、`inputs/`、`__pycache__`、`.git`、`output/` 等（防真实 key/隐私进镜像）。
- 因本机有 Docker，**真 build + 真 run 验证**（`/health` 返回 200 视为通过）。

**为什么这么设计（面试点）**：容器化解决"我电脑能跑、你电脑跑不了"的环境一致性，可讲"已容器化并验证运行"。

**安全**：`.dockerignore` 必须排除 `.env` 和 `inputs/`，与现有 `.gitignore` 保持一致，绝不把真实 key/简历/头像打进镜像。

---

## 六、依赖与环境约束

**新增依赖**（装时用阿里云镜像 + `--timeout 120 --retries 8`）：
- `fastapi`、`uvicorn`、`pydantic`（升级1）
- `langchain`、`langchain-openai`、`faiss-cpu`（升级3；FAISS 装不动再退 `chromadb`）

**环境约束（沿用交接文档第六节）**：
1. 项目目录 `D:\ClaudeCode\JD-Agent`。
2. Shell 是 Windows Git Bash。
3. 装依赖用阿里云镜像 + 超时重试。
4. Python `/d/Python310/python`（3.10.11）。
5. 控制台 GBK 编码，跑脚本加 `PYTHONIOENCODING=utf-8 PYTHONUTF8=1`。
6. `.env` 新增 embedding 三字段，`.env.example` 同步（不含真实值）。

---

## 七、验证标准（每个升级"完成"的定义）

| 升级 | 完成标准 |
|---|---|
| 升级1 FastAPI | `/health` 返回 200；`/optimize` 参数校验生效；新增测试通过；现有 16 测试仍全过 |
| 升级3 RAG | 硅基流动 embedding 测试请求先跑通；`build_index`/`ask` 端到端能对简历/JD 问答；切块/检索单元测试通过 |
| 升级2 Docker | `docker build` 成功；`docker run` 起容器后 `/health` 返回 200；`.dockerignore` 确认无 `.env`/`inputs` 入镜像 |
| 全局 | 现有核心逻辑零改动；README 补充三个升级的用法 |

---

## 八、非目标（YAGNI，明确不做）

- 不做对话式前端界面（保持任务型定位，与交接文档第四节一致）。
- 不做用户系统/鉴权/数据库持久化（面试 demo 不需要）。
- 不做多文档大规模知识库（只针对单份简历+JD 的 RAG，聚焦）。
- 不搞 Dify（已与用户达成共识，自研更值钱）。
- 不补 PyTorch/微调（放弃岗1/2）。
