"""代码开发工作流"""
from typing import Dict, Any, List, Callable
from ..ui.console_output import console


class CodeDevelopmentFlow:
    """
    代码开发工作流

    定义标准的开发流程：
    需求分析 → 代码编写 → 执行验证 → 代码审查 → (循环改进)
    """

    def __init__(
        self,
        coder_agent,
        reviewer_agent,
        executor_agent,
        max_iterations: int = 5,
    ):
        self.coder = coder_agent
        self.reviewer = reviewer_agent
        self.executor = executor_agent
        self.max_iterations = max_iterations
        self.history: List[Dict[str, Any]] = []

    def run(self, task: str) -> Dict[str, Any]:
        """
        运行完整的开发工作流

        Args:
            task: 用户任务描述

        Returns:
            执行结果
        """
        console.section(f"🚀 开始开发流程: {task}")

        result = {
            "task": task,
            "success": False,
            "iterations": 0,
            "history": [],
        }

        for i in range(self.max_iterations):
            result["iterations"] = i + 1
            console.separator()
            console.info(f"📍 迭代 {i + 1}/{self.max_iterations}")

            step_result = self._run_iteration(task, i + 1)
            result["history"].append(step_result)

            if step_result.get("approved"):
                result["success"] = True
                console.success("🎉 开发流程完成，代码通过审查！")
                break

            # 更新任务，加入反馈
            feedback = step_result.get("feedback", "")
            task = f"{task}\n\n反馈：{feedback}\n\n请根据反馈改进代码。"

        if not result["success"]:
            console.error("达到最大迭代次数，代码未通过审查")

        self.history.append(result)
        return result

    def _run_iteration(self, task: str, iteration: int) -> Dict[str, Any]:
        """执行单次迭代"""
        step_result = {
            "iteration": iteration,
            "code_written": False,
            "executed": False,
            "reviewed": False,
            "approved": False,
            "feedback": "",
        }

        # 阶段1：编写代码
        console.think(self.coder.name, "理解需求并编写代码...")
        code_result = self.coder.write_code(task)
        step_result["code_written"] = True
        step_result["code_result"] = code_result

        # 提取代码文件路径
        file_path = self._extract_path(code_result)
        if not file_path:
            step_result["feedback"] = "无法确定代码文件路径"
            return step_result

        # 阶段2：执行验证
        console.think(self.executor.name, "运行代码验证...")
        exec_result = self.executor.run_file(file_path)
        step_result["executed"] = True
        step_result["exec_result"] = str(exec_result)

        if not exec_result.success:
            step_result["feedback"] = f"代码执行失败: {exec_result.error}"
            console.feedback(self.executor.name, step_result["feedback"])
            return step_result

        # 阶段3：代码审查
        console.think(self.reviewer.name, "审查代码质量...")
        review_result = self.reviewer.review_file(file_path, task)
        step_result["reviewed"] = True
        step_result["review_result"] = str(review_result)

        if review_result.passed:
            step_result["approved"] = True
            console.feedback(self.reviewer.name, "代码通过审查！")
        else:
            issues = ", ".join(review_result.issues)
            suggestions = ", ".join(review_result.suggestions)
            step_result["feedback"] = f"问题: {issues}。建议: {suggestions}"
            console.feedback(self.reviewer.name, step_result["feedback"])

        return step_result

    def _extract_path(self, text: str) -> str:
        """从文本中提取文件路径"""
        import re
        patterns = [
            r'workspace/[^\s]+\.(py|js|ts|java|go)',
            r'\./[^\s]+\.(py|js|ts|java|go)',
            r'[^\s]+\.(py|js|ts|java|go)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return ""
