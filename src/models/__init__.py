"""模型模块"""
from .llm_factory import create_minimax_llm, create_llm_from_config, LLMFactory

__all__ = ["create_minimax_llm", "create_llm_from_config", "LLMFactory"]
