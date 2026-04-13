"""LangChain 模型工厂 - 封装MiniMax模型"""
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.language_models import BaseChatModel


def create_minimax_llm(
    model_name: str = "MiniMax-M2.7",
    api_key: str = "",
    base_url: str = "",
    temperature: float = 0.7,
    max_tokens: int = 8192,  # 增加token限制
    request_timeout: int = 120,  # 2分钟超时
) -> ChatOpenAI:
    """
    创建MiniMax模型的LangChain封装

    Args:
        model_name: 模型名称，默认 MiniMax-M2.7
        api_key: API密钥
        base_url: API基础URL
        temperature: 温度参数
        max_tokens: 最大token数
        request_timeout: 请求超时时间（秒）

    Returns:
        ChatOpenAI 实例
    """
    return ChatOpenAI(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
        temperature=temperature,
        max_tokens=max_tokens,
        request_timeout=request_timeout,
    )


def create_llm_from_config(config: dict) -> ChatOpenAI:
    """从配置字典创建LLM实例"""
    return create_minimax_llm(
        model_name=config.get("model_name", "MiniMax-M2.7"),
        api_key=config.get("api_key", ""),
        base_url=config.get("base_url", ""),
        temperature=config.get("temperature", 0.7),
    )


class LLMFactory:
    """LLM工厂类 - 便于管理多个模型实例"""

    def __init__(self, third_party_config: dict, official_config: dict):
        self.third_party = create_llm_from_config(third_party_config)
        self.official = create_llm_from_config(official_config)

    def get_llm(self, provider: str = "third_party") -> ChatOpenAI:
        """获取指定提供者的LLM"""
        if provider == "third_party":
            return self.third_party
        elif provider == "official":
            return self.official
        else:
            raise ValueError(f"Unknown provider: {provider}")
