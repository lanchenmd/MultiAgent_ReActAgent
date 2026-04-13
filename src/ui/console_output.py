"""CLI可视化输出 - 颜色区分展示ReAct循环"""
import sys
from datetime import datetime
from enum import Enum
from typing import Optional


class OutputType(Enum):
    """输出类型枚举"""
    THINK = "THINK"
    ACT = "ACT"
    OBSERVE = "OBSERVE"
    FEEDBACK = "FEEDBACK"
    WAITING = "WAITING"
    INFO = "INFO"
    SUCCESS = "SUCCESS"
    ERROR = "ERROR"
    AGENT = "AGENT"


class ConsoleOutput:
    """控制台输出管理器"""

    # ANSI颜色码
    COLORS = {
        OutputType.THINK: "\033[93m",      # 黄色
        OutputType.ACT: "\033[94m",         # 蓝色
        OutputType.OBSERVE: "\033[92m",     # 绿色
        OutputType.FEEDBACK: "\033[91m",    # 红色
        OutputType.WAITING: "\033[90m",     # 灰色
        OutputType.INFO: "\033[96m",        # 青色
        OutputType.SUCCESS: "\033[92m",     # 绿色
        OutputType.ERROR: "\033[91m",       # 红色
        OutputType.AGENT: "\033[95m",       # 紫色
    }
    BOLD = "\033[1m"
    RESET = "\033[0m"

    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.indent_level = 0

    def _format_header(self, output_type: OutputType, agent_name: Optional[str] = None) -> str:
        """格式化输出头"""
        color = self.COLORS.get(output_type, "")
        timestamp = datetime.now().strftime("%H:%M:%S")

        if agent_name:
            header = f"{color}[{timestamp}] {self.BOLD}{output_type.value}{self.RESET} ({agent_name})"
        else:
            header = f"{color}[{timestamp}] {self.BOLD}{output_type.value}{self.RESET}"

        indent = "  " * self.indent_level
        return f"{indent}{header}"

    def print(self, message: str, output_type: OutputType = OutputType.INFO, agent_name: Optional[str] = None):
        """打印带颜色的消息"""
        if not self.verbose and output_type not in [OutputType.ERROR, OutputType.SUCCESS]:
            return

        header = self._format_header(output_type, agent_name)
        print(f"{header}: {message}", file=sys.stdout)

    def think(self, agent_name: str, thought: str):
        """打印思考过程"""
        self.print(f"🧠 {thought}", OutputType.THINK, agent_name)

    def act(self, agent_name: str, action: str):
        """打印执行动作"""
        self.print(f"⚡ {action}", OutputType.ACT, agent_name)

    def observe(self, agent_name: str, observation: str):
        """打印观察结果"""
        self.print(f"👁 {observation}", OutputType.OBSERVE, agent_name)

    def feedback(self, agent_name: str, feedback: str):
        """打印反馈"""
        self.print(f"💬 {feedback}", OutputType.FEEDBACK, agent_name)

    def waiting(self, agent_name: str, message: str = "等待中..."):
        """打印等待状态"""
        self.print(f"⏳ {message}", OutputType.WAITING, agent_name)

    def info(self, message: str):
        """打印一般信息"""
        self.print(message, OutputType.INFO)

    def success(self, message: str):
        """打印成功信息"""
        self.print(f"✅ {message}", OutputType.SUCCESS)

    def error(self, message: str):
        """打印错误信息"""
        self.print(f"❌ {message}", OutputType.ERROR)

    def agent_start(self, agent_name: str, role: str):
        """打印Agent启动"""
        self.print(f"🚀 启动 {role}", OutputType.AGENT, agent_name)

    def agent_end(self, agent_name: str, role: str, status: str = "完成"):
        """打印Agent结束"""
        self.print(f"🏁 {role} {status}", OutputType.AGENT, agent_name)

    def section(self, title: str):
        """打印分隔标题"""
        print(f"\n{'='*60}", file=sys.stdout)
        print(f"{self.BOLD}  {title}{self.RESET}", file=sys.stdout)
        print(f"{'='*60}\n", file=sys.stdout)

    def indent(self):
        """增加缩进"""
        self.indent_level += 1

    def dedent(self):
        """减少缩进"""
        self.indent_level = max(0, self.indent_level - 1)

    def separator(self):
        """打印分隔线"""
        print(f"{'-'*60}", file=sys.stdout)


# 全局实例
console = ConsoleOutput(verbose=True)
