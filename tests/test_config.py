import os
import pytest
from config import load_config


def test_load_config_reads_env(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "sk-test")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    cfg = load_config()
    assert cfg.api_key == "sk-test"
    assert cfg.model == "test-model"


def test_load_config_missing_key_raises(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        load_config()


def test_load_config_has_embedding_defaults(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "sk-test")
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    monkeypatch.delenv("EMBEDDING_API_BASE", raising=False)
    cfg = load_config()
    assert cfg.embedding_model == "BAAI/bge-m3"
    assert cfg.embedding_api_base == "https://api.siliconflow.cn/v1"
