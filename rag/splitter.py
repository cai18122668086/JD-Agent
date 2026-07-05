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
