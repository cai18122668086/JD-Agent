from fastapi.testclient import TestClient
import api

client = TestClient(api.app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_optimize_missing_field_returns_422():
    r = client.post("/optimize", json={"jd": "只有jd没有resume"})
    assert r.status_code == 422


def test_optimize_calls_run_agent(monkeypatch):
    monkeypatch.setattr(api, "run_agent", lambda jd, resume: {"final_score": 88})
    r = client.post("/optimize", json={"jd": "后端岗", "resume": "我会 python"})
    assert r.status_code == 200
    assert r.json()["final_score"] == 88


def test_ask_calls_rag(monkeypatch):
    monkeypatch.setattr(api, "rag_ask",
                        lambda jd, resume, question: {"answer": "会 Python", "contexts": ["片段"]})
    r = client.post("/ask", json={"jd": "后端", "resume": "我的简历", "question": "会 python 吗"})
    assert r.status_code == 200
    assert r.json()["answer"] == "会 Python"


def test_ask_missing_question_returns_422():
    r = client.post("/ask", json={"jd": "后端", "resume": "简历"})  # 缺 question
    assert r.status_code == 422
