"""配置管理"""
import os
import yaml
from typing import Dict, Any


def load_config(config_path: str = None) -> Dict[str, Any]:
    """加载配置文件"""
    if config_path is None:
        # 默认从config目录加载
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "config",
            "settings.yaml"
        )

    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_api_config(config: Dict[str, Any], provider: str = "third_party") -> Dict[str, str]:
    """获取指定provider的API配置"""
    return {
        "api_key": config.get(provider, {}).get("api_key", ""),
        "base_url": config.get(provider, {}).get("base_url", ""),
        "model_name": config.get(provider, {}).get("model_name", "MiniMax-M2.7"),
    }


class Config:
    """配置类"""

    def __init__(self, config_path: str = None):
        self._config = load_config(config_path)

    @property
    def third_party(self) -> Dict[str, str]:
        return get_api_config(self._config, "third_party")

    @property
    def official(self) -> Dict[str, str]:
        return get_api_config(self._config, "official")

    @property
    def agents(self) -> Dict[str, Any]:
        return self._config.get("agents", {})

    @property
    def max_iterations(self) -> int:
        return self.agents.get("max_iterations", 5)

    @property
    def temperature(self) -> float:
        return self.agents.get("temperature", 0.7)

    @property
    def verbose(self) -> bool:
        return self.agents.get("verbose", True)
