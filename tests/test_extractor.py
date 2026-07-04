import pytest
from extractor import extract_text


def test_extract_txt(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("你好世界", encoding="utf-8")
    assert extract_text(str(f)) == "你好世界"


def test_extract_missing_file():
    with pytest.raises(FileNotFoundError):
        extract_text("不存在.txt")


def test_extract_unsupported_ext(tmp_path):
    f = tmp_path / "a.docx"
    f.write_text("x", encoding="utf-8")
    with pytest.raises(ValueError):
        extract_text(str(f))
