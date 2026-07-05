from llm_client import _parse_json_robust, _full_model
from types import SimpleNamespace


def _cfg(model, provider):
    return SimpleNamespace(model=model, provider=provider)


def test_full_model_adds_provider_prefix():
    # OpenAI 兼容中转站：provider=openai → 自动拼成 openai/xxx
    assert _full_model(_cfg("claude-sonnet-4-6", "openai")) == "openai/claude-sonnet-4-6"


def test_full_model_respects_existing_prefix():
    # 用户已自己写了前缀，不重复加
    assert _full_model(_cfg("openai/gpt-4o", "anthropic")) == "openai/gpt-4o"


def test_full_model_no_provider():
    assert _full_model(_cfg("claude-sonnet-4-6", "")) == "claude-sonnet-4-6"


def test_parse_clean_json():
    assert _parse_json_robust('{"a": 1}') == {"a": 1}


def test_parse_markdown_wrapped():
    assert _parse_json_robust('```json\n{"a": 1}\n```') == {"a": 1}


def test_parse_unescaped_quote():
    # 模型常见错误：字符串内未转义引号，严格 json.loads 会崩，json_repair 兜底
    bad = '{"reason": "强化"脚本开发"能力"}'
    result = _parse_json_robust(bad)
    assert isinstance(result, dict)
    assert "reason" in result


def test_complete_text_returns_stripped_content(monkeypatch):
    import llm_client
    from types import SimpleNamespace

    def fake_completion(**kwargs):
        msg = SimpleNamespace(content="  你好，我是答案  ")
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)])

    monkeypatch.setattr(llm_client.litellm, "completion", fake_completion)
    monkeypatch.setenv("LLM_API_KEY", "sk-test")
    out = llm_client.complete_text("问题", system_prompt="你是助手")
    assert out == "你好，我是答案"
