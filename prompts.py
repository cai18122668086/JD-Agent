"""三套中文提示词：分析、生成、评估。用 .format() 填充。"""

ANALYZE_PROMPT = """你是资深招聘顾问。对照目标岗位 JD 分析这份简历。

【目标岗位 JD】
{jd}

【简历原文】
{resume}

请输出 JSON，结构如下：
{{
  "score": 整数0-100(当前简历与JD的匹配度),
  "gaps": [ {{"skill": "JD要求但简历缺失或偏弱的技能", "reason": "为什么重要"}} ],
  "suggestions": [ "针对性的简历修改建议（具体到怎么改）" ]
}}
只输出 JSON。"""

GENERATE_PROMPT = """你是简历优化专家。基于原简历和分析建议，产出优化后的简历结构化数据。
要求：紧扣 JD、量化成果、突出与岗位相关的经历；不得编造不存在的经历。
语言：全中文。

【简历原文】
{resume}

【分析建议】
{analysis}

【上一轮的改进反馈（若有）】
{feedback}

请严格输出以下 JSON 结构（字段齐全，缺失填空字符串或空数组）：
{{
  "name": "", "gender_age": "",
  "contact": {{"电话": "", "微信": "", "邮箱": ""}},
  "job_intent": {{"求职意向": "", "期望薪资": "", "期望城市": ""}},
  "certificates": [],
  "advantages": [],
  "work": [ {{"org": "", "role": "", "date": "", "bullets": []}} ],
  "projects": [ {{"name": "", "role": "", "date": "", "tech": "", "bullets": []}} ],
  "education": [ {{"school": "", "degree": "", "major": "", "date": "", "bullets": []}} ]
}}
只输出 JSON。"""

EVALUATE_PROMPT = """你是严格的简历评审。对照 JD 评估这份优化后的简历。

【目标岗位 JD】
{jd}

【优化后简历(JSON)】
{resume_json}

请输出 JSON：
{{
  "score": 整数0-100(优化后简历与JD的匹配度),
  "issues": [ "仍存在的不足，越具体越好（供下一轮改进用）" ]
}}
只输出 JSON。"""
