"""反思循环用：让模型对照 JD 给优化后的简历打分并指出不足。"""
import json

from llm_client import complete_json
from prompts import EVALUATE_PROMPT


def evaluate(resume_struct: dict, jd: str) -> dict:
    prompt = EVALUATE_PROMPT.format(
        jd=jd,
        resume_json=json.dumps(resume_struct, ensure_ascii=False),
    )
    return complete_json(prompt, system_prompt="你是严格的简历评审。", max_tokens=2048)
