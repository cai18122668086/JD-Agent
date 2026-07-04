from agent import reflection_loop


def test_loop_stops_when_score_high():
    calls = {"gen": 0, "eval": 0}

    def fake_generate(resume, analysis, feedback):
        calls["gen"] += 1
        return {"name": "x"}

    def fake_evaluate(struct, jd):
        calls["eval"] += 1
        return {"score": 95, "issues": []}

    struct, score = reflection_loop(
        "jd", "resume", {"score": 60},
        generate_fn=fake_generate, evaluate_fn=fake_evaluate,
        threshold=85, max_rounds=3)
    assert score == 95
    assert calls["gen"] == 1  # 一轮就达标


def test_loop_respects_max_rounds():
    def fake_generate(resume, analysis, feedback):
        return {"name": "x"}

    def fake_evaluate(struct, jd):
        return {"score": 50, "issues": ["还差很多"]}

    struct, score = reflection_loop(
        "jd", "resume", {"score": 60},
        generate_fn=fake_generate, evaluate_fn=fake_evaluate,
        threshold=85, max_rounds=3)
    assert score == 50  # 始终不达标，但不会无限循环
