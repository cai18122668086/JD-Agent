"""读取 .env 配置。职责单一：只负责把配置读出来。"""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    model: str
    api_key: str
    api_base: str
    provider: str


def load_config() -> Config:
    api_key = os.getenv("LLM_API_KEY", "")
    if not api_key:
        raise RuntimeError("未配置 LLM_API_KEY，请复制 .env.example 为 .env 并填写")
    return Config(
        model=os.getenv("LLM_MODEL", "claude-sonnet-4-6"),
        api_key=api_key,
        api_base=os.getenv("LLM_API_BASE", ""),
        provider=os.getenv("LLM_PROVIDER", "anthropic"),
    )
