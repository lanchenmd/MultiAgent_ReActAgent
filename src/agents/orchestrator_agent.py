"""Orchestrator Agent - 任务编排Agent"""
from typing import List, Dict, Any, Optional
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from .base_agent import ReActAgent
from .coder_agent import CoderAgent
from .reviewer_agent import ReviewerAgent
from .executor_agent import ExecutorAgent
from ..ui.console_output import console


ORCHESTRATOR_SYSTEM_PROMPT = """你是一个专业的软件架构师和项目经理。

你的职责：
1. 分析用户需求并分解为可执行的子任务
2. 协调Coder、Executor、Reviewer的工作
3. 判断任务何时完成
4. 跟踪迭代进度并在达到最大迭代时停止

工作流程：
1. 分析需求 → 2. 分配任务 → 3. 收集结果 → 4. 判断是否完成

当所有子任务都通过审查时，任务完成。
当达到最大迭代次数时，任务失败。

你必须始终用中文回复。
"""


class OrchestratorAgent(ReActAgent):
    """
    编排Agent - 负责分解任务、协调子Agent、整合结果

    工作流程：
    1. 接收用户任务
    2. 分解为子任务
    3. 协调Coder/Reviewer/Executor完成
    4. 控制循环直到完成
    5. 整合最终结果
    """

    def __init__(
        self,
        name: str = "Orchestrator",
        llm: BaseChatModel = None,
        sub_agents: List[ReActAgent] = None,
        max_iterations: int = 5,
    ):
        super().__init__(
            name=name,
            role="任务编排",
            llm=llm,
            tools=[],  # Orchestrator不直接使用工具
            system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
            max_iterations=max_iterations,
        )

        self.coder: Optional[CoderAgent] = None
        self.reviewer: Optional[ReviewerAgent] = None
        self.executor: Optional[ExecutorAgent] = None

        if sub_agents:
            self._assign_roles(sub_agents)

    def _assign_roles(self, agents: List[ReActAgent]):
        """为子Agent分配角色"""
        for agent in agents:
            if isinstance(agent, CoderAgent):
                self.coder = agent
            elif isinstance(agent, ReviewerAgent):
                self.reviewer = agent
            elif isinstance(agent, ExecutorAgent):
                self.executor = agent

    def set_agents(self, coder: CoderAgent, reviewer: ReviewerAgent, executor: ExecutorAgent):
        """设置子Agent"""
        self.coder = coder
        self.reviewer = reviewer
        self.executor = executor

    def decompose_task(self, task: str) -> List[Dict[str, str]]:
        """分解任务为子任务"""
        prompt = f"""任务：{task}

请将这个任务分解为多个子任务。
输出格式（JSON数组）：
[
  {{"step": 1, "description": "子任务描述", "agent": "Coder/Reviewer/Executor"}},
  ...
]

解释：
- agent字段指定由哪个Agent执行：Coder（编码）、Reviewer（审查）、Executor（执行）
- 请根据任务复杂度决定子任务数量，一般2-5个为宜"""

        response = self.llm.invoke([SystemMessage(content=self.system_prompt), HumanMessage(content=prompt)])
        plan_response = response.content if hasattr(response, 'content') else str(response)

        console.think(self.name, f"任务分解: {plan_response[:200]}...")

        # 解析JSON
        try:
            import json
            start = plan_response.find('[')
            end = plan_response.rfind(']') + 1
            if start != -1 and end != 0:
                sub_tasks = json.loads(plan_response[start:end])
                return sub_tasks
        except:
            pass

        # 默认分解
        return [
            {"step": 1, "description": "编写代码", "agent": "Coder"},
            {"step": 2, "description": "运行代码验证", "agent": "Executor"},
            {"step": 3, "description": "审查代码", "agent": "Reviewer"},
        ]

    def run(self, task: str) -> Dict[str, Any]:
        """
        运行完整的工作流

        Args:
            task: 用户任务

        Returns:
            最终结果
        """
        console.section(f"🚀 开始任务: {task}")
        console.info(f"最大迭代次数: {self.max_iterations}")

        if not all([self.coder, self.reviewer, self.executor]):
            console.error("子Agent未正确配置")
            return {"success": False, "error": "子Agent配置不完整"}

        result = {
            "task": task,
            "iterations": 0,
            "success": False,
            "steps": [],
            "final_code": None,
        }

        # 分解任务
        sub_tasks = self.decompose_task(task)
        console.info(f"任务已分解为 {len(sub_tasks)} 个子任务")

        # 执行循环
        for iteration in range(self.max_iterations):
            result["iterations"] = iteration + 1
            console.separator()
            console.section(f"📍 迭代 {iteration + 1}/{self.max_iterations}")

            iteration_result = {"step": iteration + 1, "actions": [], "success": False}

            # 步骤1：Coder编写代码
            console.agent_start(self.coder.name, "程序员")
            console.info("等待Coder编写代码...")

            # Coder理解需求并编写代码
            code_file = self.coder.understand_requirement(task)
            code_result = self.coder.write_code(task)

            iteration_result["actions"].append({
                "agent": "Coder",
                "result": code_result,
            })
            console.agent_end(self.coder.name, "程序员")

            # 提取代码文件路径
            code_file_path = self._extract_file_path(code_result)
            result["final_code"] = code_file_path

            # 步骤2：Executor运行代码
            console.agent_start(self.executor.name, "执行Agent")
            console.info("运行代码验证...")

            if code_file_path:
                exec_result = self.executor.run_file(code_file_path)
                iteration_result["actions"].append({
                    "agent": "Executor",
                    "result": str(exec_result),
                })
                console.agent_end(self.executor.name, "执行Agent")

                if not exec_result.success:
                    console.feedback(self.executor.name, "代码执行失败，需要修复")
                    # 更新上下文让Coder修复
                    task = f"{task}\n\n代码执行失败，错误信息：{exec_result.error}\n请修复代码。"
                    continue

            # 步骤3：Reviewer审查代码
            console.agent_start(self.reviewer.name, "审查员")
            console.info("审查代码质量...")

            if code_file_path:
                review_result = self.reviewer.review_file(code_file_path, task)
                iteration_result["actions"].append({
                    "agent": "Reviewer",
                    "result": str(review_result),
                })

                if not review_result.passed:
                    console.feedback(self.reviewer.name, f"审查未通过: {', '.join(review_result.issues)}")
                    console.agent_end(self.reviewer.name, "审查员")

                    # 让Coder根据审查意见修复
                    task = f"""{task}

审查反馈：
问题：{', '.join(review_result.issues)}
建议：{', '.join(review_result.suggestions)}

请根据审查意见修复代码。"""

                    result["steps"].append(iteration_result)
                    continue

            console.agent_end(self.reviewer.name, "审查员")

            # 所有步骤都通过了
            iteration_result["success"] = True
            result["steps"].append(iteration_result)
            result["success"] = True
            console.success("🎉 任务完成！")

            break

        if not result["success"]:
            console.error(f"达到最大迭代次数，任务未完成")

        return result

    def _extract_file_path(self, result: str) -> str:
        """从结果中提取文件路径"""
        # 简单查找workspace或./开头的路径
        import re
        match = re.search(r'(workspace/[^\s]+\.(py|js|ts|java|go)|./[^\s]+\.(py|js|ts|java|go))', result)
        if match:
            return match.group(1)
        return ""


import os
