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
