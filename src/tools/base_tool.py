"""工具基类"""
from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseTool(ABC):
    """所有工具的基类"""

    name: str = ""
    description: str = ""

    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行工具操作"""
        pass

    def __repr__(self) -> str:
        return f"<Tool: {self.name}>"
