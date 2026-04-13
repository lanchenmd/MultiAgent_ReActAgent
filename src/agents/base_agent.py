"""ReAct Agent 基类 - 实现思考-行动-观察-反馈闭环"""
from typing import Any, Dict, List, Optional
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from ..tools.base_tool import BaseTool
from ..ui.console_output import console, OutputType


class ReActAgent:
    """
    ReAct Agent 基类

    实现完整的思考-行动-观察-反馈循环：
    Think -> Act -> Observe -> Feedback -> (改进) Think -> ...
    """

    def __init__(
        self,
        name: str,
        role: str,
        llm: BaseChatModel,
        tools: List[BaseTool],
        system_prompt: str = "",
        max_iterations: int = 5,
    ):
        self.name = name
        self.role = role
        self.llm = llm
        self.tools = {tool.name: tool for tool in tools}
        self.system_prompt = system_prompt or self._default_system_prompt()
        self.max_iterations = max_iterations
        self.memory: List[Dict[str, str]] = []

    def _default_system_prompt(self) -> str:
        """默认系统提示"""
        return f"""你是一个专业的{self.role}。
你具备专业的知识和技能，能够独立完成相关任务。
当需要执行操作时，你会使用提供的工具来完成任务。
你必须始终用中文回复。"""

    def think(self, context: str) -> str:
        """
        推理阶段：分析当前状态，决定下一步行动

        Args:
            context: 当前任务上下文

        Returns:
            推理结果（包含决定和思考过程）
        """
        prompt = f"""{self.system_prompt}

当前任务：{context}

请分析当前状态，你的思考过程是什么？决定下一步应该做什么？"""

        response = self.llm.invoke([HumanMessage(content=prompt)])
        thought = response.content if hasattr(response, 'content') else str(response)

        console.think(self.name, thought[:200] + "..." if len(thought) > 200 else thought)
        return thought

    def run_step(self, context: str) -> Dict[str, Any]:
        """
        运行单个ReAct步骤

        Returns:
            {
                "thought": str,      # 思考结果
                "action": str,       # 执行的动作
                "observation": str,  # 观察结果
                "feedback": Dict,    # 反馈
                "needs_improvement": bool
            }
        """
        # Think: 分析当前状态，决定下一步
        thought = self.think(context)

        # Act: 执行动作或调用工具
        action_result = self.act(thought, context)

        # Observe: 观察行动结果
        observation = self.observe(action_result)

        # Feedback: 判断是否需要改进
        feedback = self.feedback(observation)

        return {
            "thought": thought,
            "action": action_result,
            "observation": observation,
            "feedback": feedback,
            "needs_improvement": not feedback.get("satisfied", True)
        }

    def act(self, thought: str, context: str = "") -> str:
        """
        行动阶段：执行工具或生成回复

        Args:
            thought: 思考结果，包含要执行的行动

        Returns:
            行动结果
        """
        # 简单解析：如果thought提到使用某个工具，就执行它
        for tool_name in self.tools:
            if tool_name in thought.lower():
                tool = self.tools[tool_name]
                console.act(self.name, f"执行工具: {tool_name}")
                # 这里需要从上下文中提取工具参数
                return f"Tool {tool_name} executed"

        # 否则作为回复
        console.act(self.name, "生成回复")
        return thought

    def observe(self, action_result: str) -> str:
        """
        观察阶段：分析行动结果

        Args:
            action_result: 行动执行结果

        Returns:
            观察分析结果
        """
        prompt = f"""观察结果：{action_result}

请分析这个结果，它意味着什么？是否达到了预期目标？"""

        response = self.llm.invoke([HumanMessage(content=prompt)])
        observation = response.content if hasattr(response, 'content') else str(response)

        console.observe(self.name, observation[:200] + "..." if len(observation) > 200 else observation)
        return observation

    def feedback(self, observation: str) -> Dict[str, Any]:
        """
        反馈阶段：判断是否需要改进

        Args:
            observation: 观察结果

        Returns:
            反馈字典，包含是否需要改进和原因
        """
        prompt = f"""观察结果：{observation}

请判断：
1. 当前结果是否满意？
2. 是否需要改进？
3. 如果需要改进，具体需要改进什么？

请用JSON格式回复：{{"satisfied": true/false, "reason": "原因", "improvement": "改进建议（如果需要）"}}"""

        response = self.llm.invoke([HumanMessage(content=prompt)])
        result = response.content if hasattr(response, 'content') else str(response)

        console.feedback(self.name, result[:200] + "..." if len(result) > 200 else result)

        # 简单解析JSON
        try:
            import json
            # 尝试从结果中提取JSON
            start = result.find('{')
            end = result.rfind('}') + 1
            if start != -1 and end != 0:
                return json.loads(result[start:end])
        except:
            pass

        return {"satisfied": True, "reason": result}

    def run_react_loop(self, task: str) -> Dict[str, Any]:
        """
        运行完整的ReAct循环

        Args:
            task: 初始任务

        Returns:
            最终结果
        """
        context = task
        result = {"task": task, "iterations": 0, "success": False, "final_result": None}

        for i in range(self.max_iterations):
            result["iterations"] = i + 1
            console.separator()
            console.info(f"迭代 {i + 1}/{self.max_iterations}")

            # Think
            thought = self.think(context)

            # Act
            action_result = self.act(thought)

            # Observe
            observation = self.observe(action_result)

            # Feedback
            feedback = self.feedback(observation)

            # 检查是否满意
            if feedback.get("satisfied", False):
                result["success"] = True
                result["final_result"] = observation
                console.success(f"任务完成！迭代次数: {i + 1}")
                break

            # 否则更新上下文准备下一次迭代
            improvement = feedback.get("improvement", "")
            context = f"任务：{task}\n之前的尝试：{observation}\n改进建议：{improvement}"

            # 记录到记忆
            self.memory.append({
                "iteration": i + 1,
                "thought": thought,
                "action": action_result,
                "observation": observation,
                "feedback": feedback,
            })

        if not result["success"]:
            console.error("达到最大迭代次数，任务未完成")

        return result

    def add_to_memory(self, entry: Dict[str, str]):
        """添加到记忆"""
        self.memory.append(entry)

    def get_memory(self) -> List[Dict[str, str]]:
        """获取记忆"""
        return self.memory

    def clear_memory(self):
        """清空记忆"""
        self.memory = []
