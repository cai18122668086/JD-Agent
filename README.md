<div align="center">

# JD-Agent · 中文简历智能优化 Agent

**读取目标岗位 JD 和你的简历 → AI 分析匹配差距 → 生成优化简历 → 反思循环自评迭代 → 输出精美双栏 HTML（可一键导出 PDF）**

Python · LLM · RAG · FastAPI · Docker

<img src="assets/demo.png" alt="生成的简历效果" width="720">

<sub>↑ 演示数据均为虚构示例，仅展示排版效果</sub>

</div>

---

## ✨ 核心特性

- **🔁 反思循环（Reflexion）** —— 生成后让模型对照 JD 自评分，不达标就带反馈**自主再改一轮**（阈值 85、最多 3 轮、返回历史最佳）。这是区别于「普通 LLM 流水线」的 Agent 自主性所在。
- **🔍 RAG 检索增强问答** —— 把 JD 与简历切块 → 向量化 → FAISS 检索最相关片段 → 依据片段回答，比整篇塞给模型更准也更省 token。
- **🛡️ json_repair 健壮解析** —— LLM 中文输出常产非法 JSON，严格解析优先、失败自动兜底修复、配合重试，稳定不崩。
- **🌐 FastAPI 接口层** —— 三个 HTTP 接口，Pydantic 自动校验参数，业务逻辑与调用方式解耦。
- **📦 Docker 容器化** —— 一条命令构建运行，`.env` 不进镜像、运行时注入，可安全分发。
- **📄 一键导出 PDF** —— 调本机 Edge/Chrome 无头打印，最忠实还原样式，无需额外安装。

## 🏗️ 架构总览

<div align="center">
<img src="assets/architecture.png" alt="系统架构" width="900">
</div>

## 🚀 快速开始

### 1. 安装依赖

```bash
git clone https://github.com/cai18122668086/JD-Agent.git
cd JD-Agent
# 国内网络建议用阿里云镜像，否则易超时
pip install -i https://mirrors.aliyun.com/pypi/simple -r requirements.txt
```

### 2. 配置 API

复制 `.env.example` 为 `.env`，填入你的密钥：

```ini
LLM_MODEL=claude-sonnet-4-6          # 你的 API 支持的模型名
LLM_API_KEY=sk-你的密钥               # 必填
LLM_API_BASE=https://你的代理地址/v1  # 官方 API 可留空
LLM_PROVIDER=openai                  # OpenAI 兼容中转站填 openai；Anthropic 官方填 anthropic

# RAG 检索用（可选，仅 /ask 需要）。siliconflow.cn 免费注册拿 key
EMBEDDING_API_KEY=sk-你的硅基流动key
```

> `.env` 已被 `.gitignore` 忽略，密钥不会被提交。

### 3. 准备输入并运行

- `inputs/jd.txt` —— 目标岗位招聘要求
- `inputs/简历.txt` 或 `inputs/简历.pdf` —— 你的简历
- `inputs/头像.jpg` —— （可选）证件照，自动嵌入简历左上角

```bash
python main.py            # 生成 output/优化简历.html，浏览器打开即精美双栏简历
python to_pdf.py          # （可选）一键导出 output/优化简历.pdf
```

## 🌐 HTTP 接口

```bash
python -m uvicorn api:app --port 8000
```

| 方法 | 路径 | 说明 | 请求体 |
|------|------|------|--------|
| `GET`  | `/health`   | 健康检查 | — |
| `POST` | `/optimize` | 分析 + 反思循环生成 | `{"jd": "...", "resume": "..."}` |
| `POST` | `/ask`      | RAG 检索增强问答 | `{"jd": "...", "resume": "...", "question": "..."}` |

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"jd":"招 Python 后端","resume":"我会 FastAPI","question":"匹配吗？"}'
```

## 📦 Docker 运行

```bash
docker build -t jd-agent:latest .
docker run -d -p 8000:8000 --env-file .env jd-agent:latest   # 运行时注入密钥
curl http://127.0.0.1:8000/health
```

> `.env` 不打进镜像（见 `.dockerignore`），密钥仅在运行时通过 `--env-file` 注入。

## 🧰 技术栈

**核心**：Python 3.10+ · litellm（调模型）· json-repair（健壮解析）· pdfplumber（PDF 提取）· python-dotenv

**接口 & 检索 & 部署**：FastAPI + Pydantic · uvicorn · LangChain（切块 / embedding / 向量库）· FAISS · 硅基流动 `BAAI/bge-m3`（embedding）· Docker

## ✅ 测试

```bash
pytest -v      # 30 passed
```

测试全部离线可复现：真实逻辑跑 `config`/`extractor`/`renderer`；`llm_client`/`agent`/`api`/`rag` 用注入的假实现或 TestClient 验证控制逻辑与编排，不烧 token、稳定可复现。

## 📄 许可与声明

个人学习作品。使用时请填入自己的 API 密钥；`.env` 及个人简历、照片均不纳入版本管理。README 中的演示简历为虚构示例。
