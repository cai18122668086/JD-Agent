"""FastAPI 接口层：把 run_agent 包成 HTTP。只 import 现有逻辑，不含业务逻辑。"""
from fastapi import FastAPI
from pydantic import BaseModel, Field

from agent import run_agent
from rag import ask as rag_ask

app = FastAPI(title="JD-Agent API", version="1.0")


class OptimizeRequest(BaseModel):
    jd: str = Field(..., min_length=1, description="职位描述 JD 原文")
    resume: str = Field(..., min_length=1, description="简历原文")


class AskRequest(BaseModel):
    jd: str = Field(..., min_length=1, description="职位描述")
    resume: str = Field(..., min_length=1, description="简历原文")
    question: str = Field(..., min_length=1, description="要问的问题")


@app.get("/health")
def health():
    """健康检查：容器/部署探活用。"""
    return {"status": "ok"}


@app.post("/optimize")
def optimize(req: OptimizeRequest):
    """跑完整 Agent 流程（分析 + 反思循环），返回 run_agent 的结果包。"""
    return run_agent(req.jd, req.resume)


@app.post("/ask")
def ask_endpoint(req: AskRequest):
    """RAG 检索增强问答：对 JD+简历建临时索引后回答 question。"""
    return rag_ask(req.jd, req.resume, req.question)
