"""RAG 包出口：对外只暴露这几个入口，内部实现（切块/向量库）可替换。"""
from rag.qa import ask
from rag.store import build_index, retrieve
from rag.splitter import split_text

__all__ = ["ask", "build_index", "retrieve", "split_text"]
