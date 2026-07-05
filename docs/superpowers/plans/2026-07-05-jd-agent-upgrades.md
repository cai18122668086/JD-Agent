# JD-Agent 第二轮升级实现计划：FastAPI + RAG + Docker

> **面向 AI 代理的工作者：** 必需子技能：使用 superpowers:subagent-driven-development（推荐）或 superpowers:executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 在不改动 JD-Agent 现有 12 个文件、16 个 pytest 全绿的前提下，叠加三个升级——FastAPI 接口层、RAG 检索问答、Docker 容器化——覆盖 Agent/RAG 实习岗关键词。

**架构：** 现有核心（`agent.run_agent` 反思循环 + `llm_client`）零改动。新增 `api.py`（HTTP 层，import 现有逻辑）、`rag/` 包（LangChain 搭骨架：切块→硅基流动 embedding→FAISS 检索→Claude 生成）、`Dockerfile`（把成品打包）。共享地基处对 `config.py`/`llm_client.py` 做**纯追加**（加 embedding 字段、加 `complete_text` 新函数），不动任何现有函数。

**技术栈：** FastAPI + Pydantic + uvicorn；LangChain（text-splitters / openai / community）+ FAISS；硅基流动 `BAAI/bge-m3` embedding（OpenAI 兼容，免费）；Docker `python:3.10-slim`。

---

## 环境约束（每个任务都适用）

1. **工作目录**：`D:\ClaudeCode\JD-Agent`（就是当前 git 仓库，直接在此实现，不开 worktree）。
2. **Shell**：Windows Git Bash。
3. **装依赖**：一律用阿里云镜像 + 超时重试：
   `/d/Python310/python -m pip install --timeout 120 --retries 8 -i https://mirrors.aliyun.com/pypi/simple <包>`
4. **Python**：`/d/Python310/python`（3.10.11）。
5. **跑脚本/测试防 GBK 崩溃**：命令前加 `PYTHONIOENCODING=utf-8 PYTHONUTF8=1`。
6. **测试命令统一**：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest <目标> -v`
7. **commit 警告**：`LF will be replaced by CRLF` 是 Windows 正常现象，忽略。
8. **push**：完成后同步两平台 `git push origin master` + `git push github master`（收尾任务统一做）。

---

## 文件结构（先锁定分解）

**新增文件：**
| 文件 | 职责 |
|------|------|
| `api.py` | FastAPI 应用：`/health`、`/optimize`、`/ask`。只 import 现有逻辑与 `rag`，不含业务逻辑 |
| `rag/__init__.py` | RAG 包出口，re-export `ask`/`build_index`/`retrieve`/`split_text` |
| `rag/splitter.py` | 切块：LangChain `RecursiveCharacterTextSplitter`，中文标点递归切。纯函数，可离线单测 |
| `rag/embeddings.py` | 构建 embedding 客户端，指向硅基流动（OpenAI 兼容） |
| `rag/store.py` | `build_index`（切块+向量化+FAISS）、`retrieve`（top-k 检索） |
| `rag/qa.py` | `ask`：建索引→检索→拼 prompt→调 `complete_text` 生成答案。依赖注入以便测试 |
| `Dockerfile` | 基于 `python:3.10-slim`，装依赖用阿里云镜像，入口 uvicorn |
| `.dockerignore` | 排除 `.env`/`inputs`/缓存，防真实 key 与隐私进镜像 |
| `tests/test_api.py` | FastAPI TestClient 测 `/health`/`/optimize`/`/ask`（mock 掉业务） |
| `tests/test_rag_splitter.py` | 切块单测 |
| `tests/test_rag_store.py` | 用假 embedding 测建索引/检索排序 |
| `tests/test_rag_qa.py` | 注入假函数测 `ask` 编排 |

**追加改动的现有文件（不动现有函数/字段，只加新的）：**
| 文件 | 改动 |
|------|------|
| `config.py` | `Config` 加 3 个带默认值的 embedding 字段；`load_config` 读对应环境变量 |
| `llm_client.py` | 新增 `complete_text()` 函数（自由文本输出，复用 `_full_model`/`load_config`） |
| `.env` / `.env.example` | 追加 `EMBEDDING_*` 三个变量 |
| `requirements.txt` | 追加 fastapi/uvicorn/httpx/langchain 系列/faiss-cpu |
| `README.md` | 收尾任务补三升级用法 |
| `tests/test_config.py` | 追加一条断言验证 embedding 默认值 |

---

# 阶段 0：共享地基（config + 依赖 + complete_text）

### 任务 1：追加依赖并安装

**文件：**
- 修改：`requirements.txt`

- [ ] **步骤 1：把 `requirements.txt` 改为如下内容**

```
litellm
json-repair
pdfplumber
python-dotenv
pytest
fastapi
uvicorn
httpx
langchain
langchain-openai
langchain-community
langchain-text-splitters
faiss-cpu
```

- [ ] **步骤 2：安装新依赖（阿里云镜像 + 超时重试）**

运行：
```bash
cd "D:/ClaudeCode/JD-Agent" && /d/Python310/python -m pip install --timeout 120 --retries 8 -i https://mirrors.aliyun.com/pypi/simple fastapi uvicorn httpx langchain langchain-openai langchain-community langchain-text-splitters faiss-cpu
```
预期：全部 `Successfully installed`。若某包超时，重跑同一命令（阿里云偶尔超时，重试即可）。

- [ ] **步骤 3：验证关键包可导入**

运行：
```bash
cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -c "import fastapi, uvicorn, httpx, langchain_text_splitters, langchain_openai, langchain_community, faiss; print('OK')"
```
预期：打印 `OK`，无 ImportError。

- [ ] **步骤 4：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add requirements.txt && git commit -m "build: 追加 FastAPI/LangChain/FAISS 依赖"
```

---

### 任务 2：config.py 追加 embedding 字段

**文件：**
- 修改：`config.py`
- 测试：`tests/test_config.py`

- [ ] **步骤 1：在 `tests/test_config.py` 末尾追加失败测试**

```python
def test_load_config_has_embedding_defaults(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "sk-test")
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    monkeypatch.delenv("EMBEDDING_API_BASE", raising=False)
    cfg = load_config()
    assert cfg.embedding_model == "BAAI/bge-m3"
    assert cfg.embedding_api_base == "https://api.siliconflow.cn/v1"
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_config.py::test_load_config_has_embedding_defaults -v`
预期：FAIL，`AttributeError: 'Config' object has no attribute 'embedding_model'`。

- [ ] **步骤 3：修改 `config.py`——`Config` 加带默认值的字段，`load_config` 读环境变量**

`Config` dataclass 改为（新增末尾三行，带默认值，保证既有直接构造不破）：
```python
@dataclass
class Config:
    model: str
    api_key: str
    api_base: str
    provider: str
    embedding_model: str = "BAAI/bge-m3"
    embedding_api_key: str = ""
    embedding_api_base: str = "https://api.siliconflow.cn/v1"
```

`load_config` 的 `return Config(...)` 改为（在原有四个参数后追加三行）：
```python
    return Config(
        model=os.getenv("LLM_MODEL", "claude-sonnet-4-6"),
        api_key=api_key,
        api_base=os.getenv("LLM_API_BASE", ""),
        provider=os.getenv("LLM_PROVIDER", "anthropic"),
        embedding_model=os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3"),
        embedding_api_key=os.getenv("EMBEDDING_API_KEY", ""),
        embedding_api_base=os.getenv("EMBEDDING_API_BASE", "https://api.siliconflow.cn/v1"),
    )
```

- [ ] **步骤 4：运行测试验证通过（含既有 config 测试不回归）**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_config.py -v`
预期：3 passed。

- [ ] **步骤 5：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add config.py tests/test_config.py && git commit -m "feat(config): 追加硅基流动 embedding 配置字段"
```

---

### 任务 3：.env 与 .env.example 追加 embedding 变量

**文件：**
- 修改：`.env`、`.env.example`

- [ ] **步骤 1：把 `.env.example` 改为如下内容**

```
# 复制为 .env 并填入你的真实值（沿用你现在能用的 API）
LLM_MODEL=claude-sonnet-4-6
LLM_API_KEY=sk-your-key-here
LLM_API_BASE=https://your-proxy-base/v1
LLM_PROVIDER=anthropic

# RAG embedding（硅基流动，OpenAI 兼容，免费）。去 siliconflow.cn 注册拿 key
EMBEDDING_MODEL=BAAI/bge-m3
EMBEDDING_API_KEY=sk-your-siliconflow-key
EMBEDDING_API_BASE=https://api.siliconflow.cn/v1
```

- [ ] **步骤 2：在真实 `.env` 末尾追加三行（保留原有 4 行不动，KEY 填你注册的真实值）**

在 `.env` 文件末尾追加：
```
EMBEDDING_MODEL=BAAI/bge-m3
EMBEDDING_API_KEY=<在此填硅基流动真实 key>
EMBEDDING_API_BASE=https://api.siliconflow.cn/v1
```
注意：`.env` 已被 `.gitignore` 忽略，不会进 git，安全。

- [ ] **步骤 3：确认 `.env` 未被 git 追踪**

运行：`cd "D:/ClaudeCode/JD-Agent" && git status --short .env`
预期：**无输出**（被 gitignore 忽略）。若有输出说明 .env 被追踪，立即停止并检查 `.gitignore`。

- [ ] **步骤 4：Commit（只提交 example，不提交真实 .env）**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add .env.example && git commit -m "docs(env): .env.example 追加 embedding 变量说明"
```

---

### 任务 4：llm_client 追加 complete_text（自由文本输出）

**文件：**
- 修改：`llm_client.py`
- 测试：`tests/test_llm_client.py`

- [ ] **步骤 1：在 `tests/test_llm_client.py` 末尾追加失败测试（monkeypatch 掉 litellm，不真调网络）**

```python
def test_complete_text_returns_stripped_content(monkeypatch):
    import llm_client
    from types import SimpleNamespace

    def fake_completion(**kwargs):
        msg = SimpleNamespace(content="  你好，我是答案  ")
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)])

    monkeypatch.setattr(llm_client.litellm, "completion", fake_completion)
    monkeypatch.setenv("LLM_API_KEY", "sk-test")
    out = llm_client.complete_text("问题", system_prompt="你是助手")
    assert out == "你好，我是答案"
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_llm_client.py::test_complete_text_returns_stripped_content -v`
预期：FAIL，`AttributeError: module 'llm_client' has no attribute 'complete_text'`。

- [ ] **步骤 3：在 `llm_client.py` 末尾追加 `complete_text` 函数（不动现有 `complete_json`）**

```python
def complete_text(prompt: str, system_prompt: str = "", max_tokens: int = 1024,
                  retries: int = 2) -> str:
    """让模型输出自由文本（非 JSON），带重试。供 RAG 问答使用。
    复用 _full_model 拼前缀与 load_config，与 complete_json 同源不同出口。"""
    cfg = load_config()
    messages = []
    if system_prompt.strip():
        messages.append({"role": "system", "content": system_prompt.strip()})
    messages.append({"role": "user", "content": prompt})

    kwargs = {"model": _full_model(cfg), "messages": messages,
              "max_tokens": max_tokens, "api_key": cfg.api_key}
    if cfg.api_base:
        kwargs["api_base"] = cfg.api_base

    last_err = None
    for attempt in range(retries + 1):
        try:
            resp = litellm.completion(**kwargs)
            content = resp.choices[0].message.content or ""
            if not content.strip():
                raise ValueError("模型返回空内容")
            return content.strip()
        except Exception as e:  # noqa: BLE001
            last_err = e
            logging.warning("complete_text 第 %d 次尝试失败：%s", attempt + 1, e)
    raise RuntimeError(f"complete_text 在 {retries + 1} 次尝试后失败：{last_err}")
```

- [ ] **步骤 4：运行测试验证通过（含既有 llm_client 测试不回归）**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_llm_client.py -v`
预期：7 passed（原 6 + 新 1）。

- [ ] **步骤 5：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add llm_client.py tests/test_llm_client.py && git commit -m "feat(llm): 新增 complete_text 自由文本输出（RAG 生成用）"
```

---

# 阶段 1：FastAPI 接口层（升级 1）

### 任务 5：api.py —— /health 与 /optimize

**文件：**
- 创建：`api.py`
- 测试：`tests/test_api.py`

> 说明：本任务先只建 `/health`、`/optimize`；`/ask` 在阶段 2 RAG 完成后（任务 11）再加，避免 import 未建好的 `rag`。

- [ ] **步骤 1：创建 `tests/test_api.py` 失败测试**

```python
from fastapi.testclient import TestClient
import api

client = TestClient(api.app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_optimize_missing_field_returns_422():
    r = client.post("/optimize", json={"jd": "只有jd没有resume"})
    assert r.status_code == 422


def test_optimize_calls_run_agent(monkeypatch):
    monkeypatch.setattr(api, "run_agent", lambda jd, resume: {"final_score": 88})
    r = client.post("/optimize", json={"jd": "后端岗", "resume": "我会 python"})
    assert r.status_code == 200
    assert r.json()["final_score"] == 88
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_api.py -v`
预期：FAIL，`ModuleNotFoundError: No module named 'api'`。

- [ ] **步骤 3：创建 `api.py`**

```python
"""FastAPI 接口层：把 run_agent 包成 HTTP。只 import 现有逻辑，不含业务逻辑。"""
from fastapi import FastAPI
from pydantic import BaseModel, Field

from agent import run_agent

app = FastAPI(title="JD-Agent API", version="1.0")


class OptimizeRequest(BaseModel):
    jd: str = Field(..., min_length=1, description="职位描述 JD 原文")
    resume: str = Field(..., min_length=1, description="简历原文")


@app.get("/health")
def health():
    """健康检查：容器/部署探活用。"""
    return {"status": "ok"}


@app.post("/optimize")
def optimize(req: OptimizeRequest):
    """跑完整 Agent 流程（分析 + 反思循环），返回 run_agent 的结果包。"""
    return run_agent(req.jd, req.resume)
```

- [ ] **步骤 4：运行测试验证通过**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_api.py -v`
预期：3 passed。

- [ ] **步骤 5：手动起服务验证一次（可选但推荐）**

运行（后台起服务，另开命令验证后关掉）：
```bash
cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m uvicorn api:app --port 8000 &
sleep 4 && curl -s http://127.0.0.1:8000/health && echo "" && kill %1
```
预期：打印 `{"status":"ok"}`。

- [ ] **步骤 6：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add api.py tests/test_api.py && git commit -m "feat(api): 新增 FastAPI 接口层 /health 与 /optimize"
```

---

# 阶段 2：RAG 模块（升级 3）

### 任务 6：前置门槛 —— 验证硅基流动 embedding 可用

> ⚠️ 这是硬门槛：不通过不要继续后面的 RAG 任务。需先在任务 3 的 `.env` 里填好真实硅基流动 key。

- [ ] **步骤 1：直接打真实 embedding 请求探活**

运行：
```bash
cd "D:/ClaudeCode/JD-Agent" && set -a && source .env && set +a && \
curl -s -m 25 -X POST "$EMBEDDING_API_BASE/embeddings" \
  -H "Authorization: Bearer $EMBEDDING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"'"$EMBEDDING_MODEL"'","input":"简历优化测试"}' | head -c 300
```
预期：返回含 `"embedding":[...]` 的 JSON（一串浮点数），**不是** `error`。
若返回 error（如 key 无效/无余额）：停下，让用户处理 key，不要继续。

- [ ] **步骤 2：记录结论（无需 commit，仅确认门槛通过）**

确认上一步返回了真实向量后，方可进入任务 7。

---

### 任务 7：rag/splitter.py —— 切块

**文件：**
- 创建：`rag/__init__.py`（先建空文件让 `rag` 成为包）、`rag/splitter.py`
- 测试：`tests/test_rag_splitter.py`

- [ ] **步骤 1：创建空的 `rag/__init__.py`**

```python
# RAG 包出口，末个任务补 re-export
```

- [ ] **步骤 2：创建 `tests/test_rag_splitter.py` 失败测试**

```python
from rag.splitter import split_text


def test_split_empty_returns_empty():
    assert split_text("") == []


def test_split_short_text_single_chunk():
    chunks = split_text("我会 Python 和 FastAPI", chunk_size=300)
    assert len(chunks) == 1


def test_split_long_text_multiple_chunks():
    long = "。".join([f"这是第{i}段经历，做过很多项目" for i in range(80)])
    chunks = split_text(long, chunk_size=200, overlap=40)
    assert len(chunks) > 1
    assert all(c.strip() for c in chunks)  # 无空块
```

- [ ] **步骤 3：运行测试验证失败**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_rag_splitter.py -v`
预期：FAIL，`ModuleNotFoundError: No module named 'rag.splitter'`。

- [ ] **步骤 4：创建 `rag/splitter.py`**

```python
"""切块：用 LangChain RecursiveCharacterTextSplitter，按中文标点递归切成带重叠的块。
块之间重叠可避免把一句话从中间劈开导致语义丢失。纯函数，无网络，便于单测。"""
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text(text: str, chunk_size: int = 300, overlap: int = 50) -> list:
    """把一段长文本切成若干块。返回非空块列表。"""
    if not text or not text.strip():
        return []
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""],
    )
    return [c for c in splitter.split_text(text) if c.strip()]
```

- [ ] **步骤 5：运行测试验证通过**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_rag_splitter.py -v`
预期：3 passed。

- [ ] **步骤 6：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add rag/__init__.py rag/splitter.py tests/test_rag_splitter.py && git commit -m "feat(rag): 切块模块 split_text"
```

---

### 任务 8：rag/embeddings.py —— 构建硅基流动 embedding 客户端

**文件：**
- 创建：`rag/embeddings.py`
- 测试：`tests/test_rag_store.py`（本任务先加一条缺 key 报错的测试；建索引测试在任务 9 补）

- [ ] **步骤 1：创建 `tests/test_rag_store.py` 并加失败测试（缺 key 抛错）**

```python
import pytest


def test_get_embeddings_missing_key_raises(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "sk-test")   # 满足 load_config 基本校验
    monkeypatch.delenv("EMBEDDING_API_KEY", raising=False)
    from rag.embeddings import get_embeddings
    with pytest.raises(RuntimeError):
        get_embeddings()
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_rag_store.py::test_get_embeddings_missing_key_raises -v`
预期：FAIL，`ModuleNotFoundError: No module named 'rag.embeddings'`。

- [ ] **步骤 3：创建 `rag/embeddings.py`**

```python
"""构建 embedding 客户端，指向硅基流动（OpenAI 兼容）。
关键点：bge-m3 非 OpenAI 官方模型，必须关掉 OpenAIEmbeddings 默认的
tiktoken 长度检查（check_embedding_ctx_length=False），否则会对未知模型名报错。"""
from langchain_openai import OpenAIEmbeddings

from config import load_config


def get_embeddings():
    """返回一个 LangChain Embeddings 对象，底层调硅基流动 /embeddings。"""
    cfg = load_config()
    if not cfg.embedding_api_key:
        raise RuntimeError(
            "未配置 EMBEDDING_API_KEY，请在 .env 填硅基流动 key（siliconflow.cn 注册）")
    return OpenAIEmbeddings(
        model=cfg.embedding_model,
        api_key=cfg.embedding_api_key,
        base_url=cfg.embedding_api_base,
        check_embedding_ctx_length=False,
    )
```

- [ ] **步骤 4：运行测试验证通过**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_rag_store.py -v`
预期：1 passed。

- [ ] **步骤 5：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add rag/embeddings.py tests/test_rag_store.py && git commit -m "feat(rag): 硅基流动 embedding 客户端 get_embeddings"
```

---

### 任务 9：rag/store.py —— 建索引与检索

**文件：**
- 创建：`rag/store.py`
- 测试：`tests/test_rag_store.py`（追加用假 embedding 的测试，不调网络）

- [ ] **步骤 1：在 `tests/test_rag_store.py` 末尾追加失败测试**

用一个确定性的假 embedding：按关键词映射到不同向量，让检索排序可预测。
**注意（LangChain 1.x 要求）：** 假 embedding 必须继承 `langchain_core.embeddings.Embeddings` 基类，否则 `FAISS.from_texts` 会把它当函数调用而报 `TypeError: object is not callable`。

```python
import pytest
from langchain_core.embeddings import Embeddings


class FakeEmbeddings(Embeddings):
    """把含'python'的文本映射到向量[1,0]，含'java'的映射到[0,1]，其余[0.5,0.5]。
    必须继承 Embeddings 基类，FAISS 才认它。"""
    def _vec(self, text):
        t = text.lower()
        if "python" in t:
            return [1.0, 0.0]
        if "java" in t:
            return [0.0, 1.0]
        return [0.5, 0.5]

    def embed_documents(self, texts):
        return [self._vec(t) for t in texts]

    def embed_query(self, text):
        return self._vec(text)


def test_build_index_and_retrieve_ranks_relevant_first():
    from rag.store import build_index, retrieve
    texts = ["我精通 Python 后端开发", "我做过 Java 企业应用"]
    store = build_index(texts, embeddings=FakeEmbeddings())
    top = retrieve(store, "有 python 经验吗", k=1)
    assert len(top) == 1
    assert "Python" in top[0]  # 最相关的应是 python 那条


def test_build_index_empty_raises():
    from rag.store import build_index
    with pytest.raises(ValueError):
        build_index(["", "   "], embeddings=FakeEmbeddings())
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_rag_store.py -v`
预期：新增两条 FAIL，`ModuleNotFoundError: No module named 'rag.store'`。

- [ ] **步骤 3：创建 `rag/store.py`**

```python
"""建向量库 + 检索。用 LangChain 的 FAISS（纯内存，pip 装 faiss-cpu 即用）。
build_index：把多段文本各自切块 → 向量化 → 存进 FAISS。
retrieve：把问题向量化 → 在库里找余弦最近的 k 块 → 返回原文。"""
from langchain_community.vectorstores import FAISS

from rag.splitter import split_text
from rag.embeddings import get_embeddings


def build_index(texts, embeddings=None):
    """texts: list[str]（如 [jd, resume]）。embeddings 可注入假实现以便测试。"""
    embeddings = embeddings or get_embeddings()
    chunks = []
    for t in texts:
        chunks.extend(split_text(t))
    if not chunks:
        raise ValueError("没有可索引的文本（切块后为空）")
    return FAISS.from_texts(chunks, embeddings)


def retrieve(store, query: str, k: int = 4) -> list:
    """返回 top-k 最相关块的原文列表。"""
    docs = store.similarity_search(query, k=k)
    return [d.page_content for d in docs]
```

- [ ] **步骤 4：运行测试验证通过**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_rag_store.py -v`
预期：3 passed。

- [ ] **步骤 5：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add rag/store.py tests/test_rag_store.py && git commit -m "feat(rag): FAISS 建索引 build_index 与检索 retrieve"
```

---

### 任务 10：rag/qa.py —— 检索增强问答编排

**文件：**
- 创建：`rag/qa.py`
- 测试：`tests/test_rag_qa.py`

- [ ] **步骤 1：创建 `tests/test_rag_qa.py` 失败测试（注入假函数，不调网络）**

```python
from rag.qa import ask


def test_ask_orchestrates_retrieve_and_llm():
    calls = {}

    def fake_build(texts):
        calls["texts"] = texts
        return "FAKE_STORE"

    def fake_retrieve(store, question, k=4):
        assert store == "FAKE_STORE"
        return ["我精通 Python", "做过 FastAPI 接口"]

    def fake_llm(prompt, system_prompt=""):
        calls["prompt"] = prompt
        return "候选人具备 Python 和 FastAPI 能力"

    result = ask("后端 JD", "我的简历", "他会 python 吗",
                 build_fn=fake_build, retrieve_fn=fake_retrieve, llm_fn=fake_llm)

    assert result["answer"] == "候选人具备 Python 和 FastAPI 能力"
    assert result["contexts"] == ["我精通 Python", "做过 FastAPI 接口"]
    assert calls["texts"] == ["后端 JD", "我的简历"]
    assert "我精通 Python" in calls["prompt"]   # 检索到的片段确实拼进了 prompt
    assert "他会 python 吗" in calls["prompt"]  # 问题也拼进了 prompt
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_rag_qa.py -v`
预期：FAIL，`ModuleNotFoundError: No module named 'rag.qa'`。

- [ ] **步骤 3：创建 `rag/qa.py`**

```python
"""RAG 问答编排：建索引 → 检索 → 拼 prompt → 调 LLM 生成答案。
build_fn / retrieve_fn / llm_fn 可注入假实现以便离线测试（与 agent.reflection_loop 同款注入风格）。"""
from rag.store import build_index, retrieve
from llm_client import complete_text

RAG_SYSTEM = ("你是资深简历顾问。只依据下面提供的资料片段回答问题，"
              "资料没提到的不要编造，就说资料未提及。")


def ask(jd: str, resume: str, question: str, k: int = 4,
        build_fn=build_index, retrieve_fn=retrieve, llm_fn=complete_text) -> dict:
    """对（JD+简历）建临时索引并回答 question。返回 {answer, contexts}。"""
    store = build_fn([jd, resume])
    contexts = retrieve_fn(store, question, k=k)
    context_block = "\n---\n".join(contexts)
    prompt = (f"资料片段：\n{context_block}\n\n"
              f"问题：{question}\n\n请依据上面片段用中文简洁回答。")
    answer = llm_fn(prompt, system_prompt=RAG_SYSTEM)
    return {"answer": answer, "contexts": contexts}
```

- [ ] **步骤 4：运行测试验证通过**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_rag_qa.py -v`
预期：1 passed。

- [ ] **步骤 5：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add rag/qa.py tests/test_rag_qa.py && git commit -m "feat(rag): 检索增强问答编排 ask"
```

---

### 任务 11：rag/__init__.py re-export + api.py 加 /ask

**文件：**
- 修改：`rag/__init__.py`、`api.py`、`tests/test_api.py`

- [ ] **步骤 1：把 `rag/__init__.py` 改为 re-export**

```python
"""RAG 包出口：对外只暴露这几个入口，内部实现（切块/向量库）可替换。"""
from rag.qa import ask
from rag.store import build_index, retrieve
from rag.splitter import split_text

__all__ = ["ask", "build_index", "retrieve", "split_text"]
```

- [ ] **步骤 2：在 `tests/test_api.py` 末尾追加 /ask 失败测试**

```python
def test_ask_calls_rag(monkeypatch):
    monkeypatch.setattr(api, "rag_ask",
                        lambda jd, resume, question: {"answer": "会 Python", "contexts": ["片段"]})
    r = client.post("/ask", json={"jd": "后端", "resume": "我的简历", "question": "会 python 吗"})
    assert r.status_code == 200
    assert r.json()["answer"] == "会 Python"


def test_ask_missing_question_returns_422():
    r = client.post("/ask", json={"jd": "后端", "resume": "简历"})  # 缺 question
    assert r.status_code == 422
```

- [ ] **步骤 3：运行测试验证失败**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_api.py::test_ask_calls_rag -v`
预期：FAIL（404，`/ask` 尚不存在）。

- [ ] **步骤 4：修改 `api.py`——顶部加 import，底部加 /ask 路由**

顶部 import 区加一行（放在 `from agent import run_agent` 下方）：
```python
from rag import ask as rag_ask
```

新增请求模型（放在 `OptimizeRequest` 类下方）：
```python
class AskRequest(BaseModel):
    jd: str = Field(..., min_length=1, description="职位描述")
    resume: str = Field(..., min_length=1, description="简历原文")
    question: str = Field(..., min_length=1, description="要问的问题")
```

文件末尾加路由：
```python
@app.post("/ask")
def ask_endpoint(req: AskRequest):
    """RAG 检索增强问答：对 JD+简历建临时索引后回答 question。"""
    return rag_ask(req.jd, req.resume, req.question)
```

- [ ] **步骤 5：运行测试验证通过**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest tests/test_api.py -v`
预期：5 passed。

- [ ] **步骤 6：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add rag/__init__.py api.py tests/test_api.py && git commit -m "feat(api): 新增 RAG 问答接口 /ask + rag 包出口"
```

---

### 任务 12：RAG 端到端真跑（真调硅基流动 + Claude）

> 用真实 API 打通全链路。需 `.env` 已填好硅基流动 key 与你现有 Claude 中转站。

- [ ] **步骤 1：写一次性验证脚本并运行**

运行：
```bash
cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -c "
from rag import ask
jd = '招聘 Python 后端实习生，要求熟悉 FastAPI、了解 RAG 与向量检索。'
resume = '蔡钰慧，通信工程本科。做过 JD-Agent：命令行简历优化 Agent，含反思循环、json_repair 兜底。会调用 LLM API。'
out = ask(jd, resume, '这位候选人和岗位在 FastAPI 与 RAG 方面匹配吗？')
print('答案：', out['answer'])
print('命中片段数：', len(out['contexts']))
"
```
预期：打印一段中文答案 + 命中片段数 ≥ 1，全程无异常。
若 embedding 报错 → 回任务 6 查 key；若 Claude 报 502/空返回 → 重跑（已内置重试）。

- [ ] **步骤 2：确认无回归（跑全量测试）**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest -v`
预期：全部 passed（原 16 + 新增约 10 条）。

- [ ] **步骤 3：无需 commit（本任务仅验证）。** 如为记录真跑结果，可在收尾任务的 README 里写入。

---

# 阶段 3：Docker 容器化（升级 2）

### 任务 13：Dockerfile 与 .dockerignore

**文件：**
- 创建：`Dockerfile`、`.dockerignore`

- [ ] **步骤 1：创建 `.dockerignore`（防真实 key 与隐私、缓存进镜像）**

```
.env
inputs/
output/
__pycache__/
*.pyc
.git/
.gitignore
.pytest_cache/
.preview/
tests/
docs/
*.md
```

- [ ] **步骤 2：创建 `Dockerfile`**

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# 先拷依赖清单并安装，利用 Docker 层缓存；用阿里云镜像 + 超时重试
COPY requirements.txt .
RUN pip install --no-cache-dir --timeout 120 --retries 8 \
    -i https://mirrors.aliyun.com/pypi/simple -r requirements.txt

# 再拷源码（.dockerignore 已排除 .env/inputs 等敏感与无关文件）
COPY . .

EXPOSE 8000

# 入口：起 FastAPI 服务
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

- [ ] **步骤 3：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add Dockerfile .dockerignore && git commit -m "build(docker): 新增 Dockerfile 与 .dockerignore"
```

---

### 任务 14：Docker 真 build + 真 run 验证

> 本机已装 Docker 29.5.2，做实机验证。

- [ ] **步骤 1：构建镜像**

运行：`cd "D:/ClaudeCode/JD-Agent" && docker build -t jd-agent:latest .`
预期：最后一行 `Successfully tagged jd-agent:latest`（或 `naming to ... jd-agent:latest done`）。
若某 pip 包超时导致失败：重跑同一 `docker build` 命令。

- [ ] **步骤 2：确认镜像内没有 .env（安全校验）**

运行：`docker run --rm jd-agent:latest sh -c "ls -a /app | grep -E '^\.env$' || echo NO_ENV"`
预期：打印 `NO_ENV`（.env 未进镜像）。若打印 `.env`，立即停止，检查 `.dockerignore`。

- [ ] **步骤 3：起容器验证 /health**

运行：
```bash
docker run -d --name jd-agent-test -p 8000:8000 jd-agent:latest
sleep 5 && curl -s http://127.0.0.1:8000/health && echo ""
docker rm -f jd-agent-test
```
预期：打印 `{"status":"ok"}`，随后容器被清理。

- [ ] **步骤 4：无需额外 commit（Dockerfile 已在任务 13 提交）。** 验证通过即可。

---

# 阶段 4：收尾（文档 + 回归 + 推送）

### 任务 15：README 补三升级用法 + 全量回归 + 双平台推送

**文件：**
- 修改：`README.md`

- [ ] **步骤 1：在 `README.md` 末尾追加"第二轮升级"小节**

追加如下内容（放在文件末尾）：

````markdown
## 第二轮升级：FastAPI + RAG + Docker

### 1. HTTP 接口（FastAPI）
```bash
PYTHONIOENCODING=utf-8 PYTHONUTF8=1 python -m uvicorn api:app --port 8000
```
- `GET  /health` 健康检查
- `POST /optimize`  body: `{"jd": "...", "resume": "..."}` → 跑分析 + 反思循环
- `POST /ask`  body: `{"jd": "...", "resume": "...", "question": "..."}` → RAG 检索增强问答

### 2. RAG 检索问答
把 JD 与简历切块 → 硅基流动 `bge-m3` 向量化 → FAISS 检索最相关片段 → Claude 依据片段回答。
需在 `.env` 配 `EMBEDDING_API_KEY`（siliconflow.cn 免费注册）。

### 3. Docker 容器化
```bash
docker build -t jd-agent:latest .
docker run -d -p 8000:8000 --env-file .env jd-agent:latest   # 运行时挂 .env 传入 key
curl http://127.0.0.1:8000/health
```
> 注意：`.env` 不打进镜像（见 `.dockerignore`），运行时用 `--env-file .env` 注入。
````

- [ ] **步骤 2：跑全量测试确认整体无回归**

运行：`cd "D:/ClaudeCode/JD-Agent" && PYTHONIOENCODING=utf-8 PYTHONUTF8=1 /d/Python310/python -m pytest -v`
预期：全部 passed（原 16 + 新增约 10 条），0 failed。

- [ ] **步骤 3：Commit**

```bash
cd "D:/ClaudeCode/JD-Agent" && git add README.md && git commit -m "docs: README 补充 FastAPI/RAG/Docker 三升级用法"
```

- [ ] **步骤 4：推送双平台**

运行：
```bash
cd "D:/ClaudeCode/JD-Agent" && git push origin master && git push github master
```
预期：两条 push 均成功。若某平台网络失败，单独重试该平台。

---

## 自检结果（写计划时已核对）

**规格覆盖度：**
- 升级1 FastAPI → 任务 5、11（/health、/optimize、/ask）✅
- 升级3 RAG（LangChain 搭骨架、硅基流动 embedding、FAISS）→ 任务 6-12 ✅
- 升级2 Docker（真 build 真 run、.dockerignore 排 .env）→ 任务 13、14 ✅
- 共享地基（config embedding 字段、complete_text）→ 任务 2、4 ✅
- 验证标准（现有 16 测试不回归）→ 任务 12、15 全量回归 ✅
- 非目标（不做鉴权/多文档/对话界面）→ 计划中未出现，符合 ✅

**占位符扫描：** 无 TODO/待定；每个代码步骤均含完整代码。唯一"待填"是 `.env` 里用户的真实硅基流动 key（任务 3/6，本就该由用户填），非计划缺陷。

**类型一致性：** `run_agent(jd, resume)`、`complete_text(prompt, system_prompt)`、`build_index(texts, embeddings=None)`、`retrieve(store, query, k)`、`ask(jd, resume, question, ...)`、`get_embeddings()`、`split_text(text, chunk_size, overlap)` 在定义任务与调用任务（qa.py、api.py、测试）中签名一致 ✅
