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
