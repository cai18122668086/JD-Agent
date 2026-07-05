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
