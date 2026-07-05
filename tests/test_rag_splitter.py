from rag.splitter import split_text


def test_split_empty_returns_empty():
    assert split_text("") == []


def test_split_short_text_single_chunk():
    chunks = split_text("我会 Python 和 FastAPI", chunk_size=300)
    assert len(chunks) == 1


def test_split_long_text_multiple_chunks():
    long = "。".join([f"这是第{i}段经历，做过很多项目" for i in range(80)])
    chunks = split_text(long, chunk_size=200, overlap=40)
    assert len(chunks) > 1
    assert all(c.strip() for c in chunks)  # 无空块
