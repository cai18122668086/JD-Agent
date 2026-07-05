from rag.qa import ask


def test_ask_orchestrates_retrieve_and_llm():
    calls = {}

    def fake_build(texts):
        calls["texts"] = texts
        return "FAKE_STORE"

    def fake_retrieve(store, question, k=4):
        assert store == "FAKE_STORE"
        return ["我精通 Python", "做过 FastAPI 接口"]

    def fake_llm(prompt, system_prompt=""):
        calls["prompt"] = prompt
        return "候选人具备 Python 和 FastAPI 能力"

    result = ask("后端 JD", "我的简历", "他会 python 吗",
                 build_fn=fake_build, retrieve_fn=fake_retrieve, llm_fn=fake_llm)

    assert result["answer"] == "候选人具备 Python 和 FastAPI 能力"
    assert result["contexts"] == ["我精通 Python", "做过 FastAPI 接口"]
    assert calls["texts"] == ["后端 JD", "我的简历"]
    assert "我精通 Python" in calls["prompt"]   # 检索到的片段确实拼进了 prompt
    assert "他会 python 吗" in calls["prompt"]  # 问题也拼进了 prompt
