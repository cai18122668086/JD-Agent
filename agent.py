"""编排整条流水线 + 反思循环（Reflexion）。这是 Agent 自主性所在。"""
import logging

from analyzer import analyze as _analyze
from generator import generate as _generate
from evaluator import evaluate as _evaluate


def reflection_loop(jd: str, resume: str, analysis: dict,
                    generate_fn=_generate, evaluate_fn=_evaluate,
                    threshold: int = 85, max_rounds: int = 3):
    """生成→自评→不达标带反馈重来，最多 max_rounds 轮。
    返回 (最佳简历结构, 最佳分数)。函数参数可注入假实现以便测试。"""
    feedback = ""
    best_struct, best_score = None, -1
    for rnd in range(1, max_rounds + 1):
        struct = generate_fn(resume, analysis, feedback)
        verdict = evaluate_fn(struct, jd)
        score = int(verdict.get("score", 0))
        logging.info("反思第 %d 轮：得分 %d", rnd, score)
        if score > best_score:
            best_struct, best_score = struct, score
        if score >= threshold:
            break
        issues = verdict.get("issues", [])
        feedback = "上一轮不足：" + "；".join(str(i) for i in issues)
    return best_struct, best_score


def run_agent(jd: str, resume: str) -> dict:
    """完整流程：分析 → 反思循环生成 → 返回结果包。"""
    analysis = _analyze(jd, resume)
    logging.info("初始匹配度：%s", analysis.get("score"))
    resume_struct, final_score = reflection_loop(jd, resume, analysis)
    return {"analysis": analysis, "resume": resume_struct, "final_score": final_score}
