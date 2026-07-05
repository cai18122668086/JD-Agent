"""调用大模型并健壮地解析 JSON。核心健壮性：json_repair 兜底 + 重试。"""
import json
import logging

import json_repair
import litellm

from config import load_config

logging.basicConfig(level=logging.INFO)


def _strip_markdown(content: str) -> str:
    """剥掉 ```json ... ``` 代码块外壳。"""
    if "```json" in content:
        content = content.split("```json", 1)[1].split("```", 1)[0]
    elif "```" in content:
        parts = content.split("```")
        if len(parts) >= 2:
            content = parts[1]
    return content.strip()


def _parse_json_robust(content: str) -> dict:
    """严格解析优先；失败则用 json_repair 兜底修复。"""
    cleaned = _strip_markdown(content)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        logging.warning("严格 JSON 解析失败，改用 json_repair 兜底")
        result = json_repair.loads(cleaned)
        if not result:
            raise ValueError("json_repair 也无法解析出 JSON")
        return result


def _full_model(cfg) -> str:
    """litellm 用 "provider/model" 前缀决定走哪家协议。
    - 模型名已自带前缀（含 /）→ 尊重用户写法，原样返回；
    - 否则用 .env 里的 LLM_PROVIDER 拼前缀，例如 openai/claude-sonnet-4-6。
    第三方 OpenAI 兼容中转站：把 LLM_PROVIDER 设为 openai 即可。"""
    if "/" in cfg.model:
        return cfg.model
    if cfg.provider:
        return f"{cfg.provider}/{cfg.model}"
    return cfg.model


def complete_json(prompt: str, system_prompt: str = "", max_tokens: int = 4096,
                  retries: int = 2) -> dict:
    """让模型输出 JSON，带重试与健壮解析。"""
    cfg = load_config()
    messages = [
        {"role": "system",
         "content": (system_prompt + "\n\n只输出合法 JSON，不要解释，不要 markdown。").strip()},
        {"role": "user", "content": prompt},
    ]
    kwargs = {"model": _full_model(cfg), "messages": messages, "max_tokens": max_tokens,
              "api_key": cfg.api_key}
    if cfg.api_base:
        kwargs["api_base"] = cfg.api_base

    last_err = None
    for attempt in range(retries + 1):
        try:
            resp = litellm.completion(**kwargs)
            content = resp.choices[0].message.content or ""
            if not content.strip():
                raise ValueError("模型返回空内容")
            return _parse_json_robust(content)
        except Exception as e:  # noqa: BLE001
            last_err = e
            logging.warning("第 %d 次尝试失败：%s", attempt + 1, e)
            messages[-1]["content"] = prompt + "\n\n重要：只输出一个合法的 JSON 对象，以 { 开头，以 } 结尾。"
    raise RuntimeError(f"complete_json 在 {retries + 1} 次尝试后失败：{last_err}")


def complete_text(prompt: str, system_prompt: str = "", max_tokens: int = 1024,
                  retries: int = 2) -> str:
    """让模型输出自由文本（非 JSON），带重试。供 RAG 问答使用。
    复用 _full_model 拼前缀与 load_config，与 complete_json 同源不同出口。"""
    cfg = load_config()
    messages = []
    if system_prompt.strip():
        messages.append({"role": "system", "content": system_prompt.strip()})
    messages.append({"role": "user", "content": prompt})

    kwargs = {"model": _full_model(cfg), "messages": messages,
              "max_tokens": max_tokens, "api_key": cfg.api_key}
    if cfg.api_base:
        kwargs["api_base"] = cfg.api_base

    last_err = None
    for attempt in range(retries + 1):
        try:
            resp = litellm.completion(**kwargs)
            content = resp.choices[0].message.content or ""
            if not content.strip():
                raise ValueError("模型返回空内容")
            return content.strip()
        except Exception as e:  # noqa: BLE001
            last_err = e
            logging.warning("complete_text 第 %d 次尝试失败：%s", attempt + 1, e)
    raise RuntimeError(f"complete_text 在 {retries + 1} 次尝试后失败：{last_err}")
