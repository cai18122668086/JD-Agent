from llm_client import _parse_json_robust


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
