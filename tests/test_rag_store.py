import pytest

# 顶层 import：让 config.py 的 load_dotenv() 在收集阶段执行完，
# 否则测试内 delenv 后再 import 会触发 load_dotenv 把 .env 里的
# EMBEDDING_API_KEY 重新写回环境变量，导致"缺 key"场景失效。
from rag.embeddings import get_embeddings


def test_get_embeddings_missing_key_raises(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "sk-test")   # 满足 load_config 基本校验
    monkeypatch.delenv("EMBEDDING_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        get_embeddings()
