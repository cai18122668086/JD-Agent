import pytest

# 顶层 import：让 config.py 的 load_dotenv() 在收集阶段执行完，
# 否则测试内 delenv 后再 import 会触发 load_dotenv 把 .env 里的
# EMBEDDING_API_KEY 重新写回环境变量，导致"缺 key"场景失效。
from rag.embeddings import get_embeddings
from langchain_core.embeddings import Embeddings


def test_get_embeddings_missing_key_raises(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "sk-test")   # 满足 load_config 基本校验
    monkeypatch.delenv("EMBEDDING_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        get_embeddings()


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
