"""第二步：生成优化后的简历结构化数据。feedback 供反思循环回填。"""
import json

from llm_client import complete_json
from prompts import GENERATE_PROMPT


def generate(resume: str, analysis: dict, feedback: str = "") -> dict:
    prompt = GENERATE_PROMPT.format(
        resume=resume,
        analysis=json.dumps(analysis, ensure_ascii=False),
        feedback=feedback or "（无，这是第一轮）",
    )
    return complete_json(prompt, system_prompt="你是简历优化专家。", max_tokens=8192)
