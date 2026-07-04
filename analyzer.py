"""第一步：分析简历与 JD 的匹配差距。"""
from llm_client import complete_json
from prompts import ANALYZE_PROMPT


def analyze(jd: str, resume: str) -> dict:
    prompt = ANALYZE_PROMPT.format(jd=jd, resume=resume)
    return complete_json(prompt, system_prompt="你是资深招聘顾问。", max_tokens=4096)
