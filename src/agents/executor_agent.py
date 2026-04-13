"""Executor Agent - 负责代码执行"""
import os
from typing import List, Dict, Any, Optional
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from .base_agent import ReActAgent
from ..tools.base_tool import BaseTool
from ..ui.console_output import console


EXECUTOR_SYSTEM_PROMPT = """你是一个专业的代码执行和测试工程师。

你的职责：
1. 执行Python代码并捕获输出和错误
2. 运行单元测试并报告覆盖率
3. 验证代码是否能正常运行
4. 提供详细的执行结果报告

当你执行测试时：
- 使用pytest框架
- 报告测试覆盖率
- 捕获并报告所有错误和异常

你必须始终用中文回复。
"""


class ExecutionResult:
    """执行结果"""

    def __init__(
        self,
        success: bool,
        output: str = "",
        error: str = "",
        return_code: int = 0,
    ):
        self.success = success
        self.output = output
        self.error = error
        self.return_code = return_code

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "output": self.output,
            "error": self.error,
            "return_code": self.return_code,
        }

    def __str__(self) -> str:
        if self.success:
            return f"✅ 执行成功\n{self.output}"
        else:
            return f"❌ 执行失败 (返回码: {self.return_code})\n错误: {self.error}\n输出: {self.output}"


class TestResult:
    """测试结果"""

    def __init__(
        self,
        success: bool,
        passed: int = 0,
        failed: int = 0,
        coverage: float = 0.0,
        output: str = "",
        errors: Optional[List[str]] = None,
    ):
        self.success = success
        self.passed = passed
        self.failed = failed
        self.coverage = coverage
        self.output = output
        self.errors = errors or []

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "passed": self.passed,
            "failed": self.failed,
            "coverage": self.coverage,
            "output": self.output,
            "errors": self.errors,
        }

    def __str__(self) -> str:
        status = "✅ 全部通过" if self.success and self.failed == 0 else "❌ 有测试失败"
        return f"{status}\n通过: {self.passed}, 失败: {self.failed}, 覆盖率: {self.coverage}%\n{self.output}"


class VerificationResult:
    """代码验证结果"""

    def __init__(
        self,
        success: bool,
        can_import: bool = False,
        can_instantiate: bool = False,
        error: str = "",
        output: str = "",
    ):
        self.success = success
        self.can_import = can_import
        self.can_instantiate = can_instantiate
        self.error = error
        self.output = output

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "can_import": self.can_import,
            "can_instantiate": self.can_instantiate,
            "error": self.error,
            "output": self.output,
        }

    def __str__(self) -> str:
        status = "✅ 验证通过" if self.success else "❌ 验证失败"
        return f"{status}\n可导入: {self.can_import}, 可实例化: {self.can_instantiate}\n{self.output}"


class ExecutorAgent(ReActAgent):
    """代码执行Agent"""

    def __init__(
        self,
        name: str = "Executor",
        llm: BaseChatModel = None,
        tools: List[BaseTool] = None,
        workspace: str = "./workspace",
    ):
        system_prompt = """你是一个代码执行Agent（Executor）。
你的职责是运行代码并报告执行结果。

工作流程：
1. 分析要执行的代码
2. 选择合适的命令执行
3. 观察并报告执行结果

你必须使用RunCommandTool来执行命令。"""

        super().__init__(
            name=name,
            role="执行Agent",
            llm=llm,
            tools=tools or [],
            system_prompt=system_prompt,
        )
        self.workspace = workspace

    def run_file(self, file_path: str, timeout: int = 30) -> ExecutionResult:
        """运行文件"""
        if "run_command" not in self.tools:
            return ExecutionResult(success=False, error="没有RunCommandTool可用")

        tool = self.tools["run_command"]

        # 确定运行命令
        if file_path.endswith(".py"):
            command = f"python3 {file_path}"
        elif file_path.endswith(".js"):
            command = f"node {file_path}"
        elif file_path.endswith(".ts"):
            command = f"npx ts-node {file_path}"
        elif file_path.endswith(".go"):
            command = f"go run {file_path}"
        elif file_path.endswith(".java"):
            command = f"java {file_path}"
        else:
            command = f"bash {file_path}"

        console.act(self.name, f"执行命令: {command}")
        result = tool.execute(command=command, cwd=self.workspace, timeout=timeout)

        exec_result = ExecutionResult(
            success=result.get("success", False),
            output=result.get("stdout", ""),
            error=result.get("stderr", ""),
            return_code=result.get("returncode", 1),
        )

        if exec_result.success:
            console.success(f"执行成功")
        else:
            console.error(f"执行失败: {exec_result.error[:100]}")

        return exec_result

    def run_tests(self, test_file: str = None, cwd: str = None) -> ExecutionResult:
        """运行测试"""
        if "run_command" not in self.tools:
            return ExecutionResult(success=False, error="没有RunCommandTool可用")

        tool = self.tools["run_command"]
        cwd = cwd or self.workspace

        if test_file:
            command = f"python3 -m pytest {test_file} -v" if test_file.endswith(".py") else f"{test_file}"
        else:
            # 尝试运行workspace下的所有测试
            command = "python3 -m pytest . -v"

        console.act(self.name, f"运行测试: {command}")
        result = tool.execute(command=command, cwd=cwd, timeout=60)

        exec_result = ExecutionResult(
            success=result.get("success", False),
            output=result.get("stdout", ""),
            error=result.get("stderr", ""),
            return_code=result.get("returncode", 0),
        )

        return exec_result

    def run_tests_with_coverage(self, test_file: str, coverage: bool = True) -> TestResult:
        """
        运行测试（带覆盖率）

        Args:
            test_file: 测试文件路径
            coverage: 是否生成覆盖率报告

        Returns:
            TestResult:
                - success: bool
                - passed: int
                - failed: int
                - coverage: float
                - output: str
                - errors: List[str]
        """
        if "run_command" not in self.tools:
            return TestResult(success=False, errors=["没有RunCommandTool可用"])

        tool = self.tools["run_command"]
        cmd = f"cd {self.workspace} && python -m pytest {test_file} -v"
        if coverage:
            cmd += " --cov=app --cov-report=term"

        console.act(self.name, f"运行测试: {cmd}")
        result = tool.execute(command=cmd, cwd=self.workspace, timeout=60)

        stdout = result.get("stdout", "")
        stderr = result.get("stderr", "")

        # 解析pytest输出获取测试结果
        passed = 0
        failed = 0
        coverage_val = 0.0
        errors = []

        # 解析passed和failed数量
        if "passed" in stdout or "failed" in stdout:
            import re
            # 查找类似 "5 passed, 1 failed" 的模式
            passed_match = re.search(r'(\d+) passed', stdout)
            failed_match = re.search(r'(\d+) failed', stdout)
            if passed_match:
                passed = int(passed_match.group(1))
            if failed_match:
                failed = int(failed_match.group(1))

        # 解析覆盖率
        if coverage:
            import re
            coverage_match = re.search(r'TOTAL\s+\d+\s+\d+\s+(\d+)%', stdout)
            if coverage_match:
                coverage_val = float(coverage_match.group(1))

        # 检查是否有错误
        if stderr:
            errors.append(stderr)

        success = result.get("success", False) and failed == 0

        console.think(self.name, f"测试完成: 通过={passed}, 失败={failed}, 覆盖率={coverage_val}%")

        return TestResult(
            success=success,
            passed=passed,
            failed=failed,
            coverage=coverage_val,
            output=stdout,
            errors=errors,
        )

    def verify_code(self, code_file: str) -> VerificationResult:
        """
        验证代码能否正常导入和运行

        Args:
            code_file: 代码文件路径

        Returns:
            VerificationResult:
                - success: bool
                - can_import: bool
                - can_instantiate: bool
                - error: str
                - output: str
        """
        if "run_command" not in self.tools:
            return VerificationResult(success=False, error="没有RunCommandTool可用")

        tool = self.tools["run_command"]
        can_import = False
        can_instantiate = False
        error_msg = ""
        output_msg = ""

        # 获取模块名（去掉.py后缀）
        module_name = code_file.replace(".py", "").replace("/", ".")

        # 尝试导入模块
        console.act(self.name, f"验证代码: 尝试导入 {module_name}")
        import_cmd = f"cd {self.workspace} && python -c 'import {module_name}'"
        import_result = tool.execute(command=import_cmd, cwd=self.workspace, timeout=30)

        if import_result.get("success", False):
            can_import = True
            output_msg += "模块导入成功\n"
        else:
            error_msg += f"模块导入失败: {import_result.get('stderr', import_result.get('stdout', ''))}\n"
            return VerificationResult(
                success=False,
                can_import=False,
                can_instantiate=False,
                error=error_msg,
                output=output_msg,
            )

        # 尝试实例化Flask app（如果代码中存在app）
        console.act(self.name, f"验证代码: 尝试实例化Flask app")
        instantiate_cmd = f"cd {self.workspace} && python -c 'from {module_name} import app; print(type(app).__name__); app'"
        instantiate_result = tool.execute(command=instantiate_cmd, cwd=self.workspace, timeout=30)

        stdout = instantiate_result.get("stdout", "")
        stderr = instantiate_result.get("stderr", "")

        # 如果输出包含app类型名，说明可以实例化
        if "Flask" in stdout or "app" in stdout.lower():
            can_instantiate = True
            output_msg += "Flask app实例化成功\n"
        elif "ImportError" not in stderr and "ModuleNotFoundError" not in stderr:
            # 如果不是导入错误，可能是代码中没有app
            output_msg += "代码中未发现Flask app\n"

        success = can_import and (can_instantiate or "未发现Flask app" in output_msg)

        console.think(self.name, f"验证完成: 可导入={can_import}, 可实例化={can_instantiate}")

        return VerificationResult(
            success=success,
            can_import=can_import,
            can_instantiate=can_instantiate,
            error=error_msg,
            output=output_msg,
        )

    def install_dependencies(self, requirements_file: str = "requirements.txt") -> ExecutionResult:
        """安装依赖"""
        if "run_command" not in self.tools:
            return ExecutionResult(success=False, error="没有RunCommandTool可用")

        if not os.path.exists(os.path.join(self.workspace, requirements_file)):
            return ExecutionResult(success=True, output="requirements.txt不存在，跳过")

        tool = self.tools["run_command"]
        command = f"pip install -r {requirements_file}"

        console.act(self.name, f"安装依赖: {command}")
        result = tool.execute(command=command, cwd=self.workspace, timeout=120)

        return ExecutionResult(
            success=result.get("success", False),
            output=result.get("stdout", ""),
            error=result.get("stderr", ""),
            return_code=result.get("returncode", 0),
        )

    def verify_code_correctness(self, code: str, test_cases: List[str] = None) -> Dict[str, Any]:
        """验证代码正确性"""
        prompt = f"""代码：
{code}

测试用例（如果提供）：
{chr(10).join(f'{i+1}. {tc}' for i, tc in enumerate(test_cases)) if test_cases else '无'}

请分析这段代码的正确性：
1. 代码能否正常运行？
2. 输出是否符合预期？
3. 是否有bug？

用中文回答，给出详细的分析。"""

        response = self.llm.invoke([SystemMessage(content=self.system_prompt), HumanMessage(content=prompt)])
        analysis = response.content if hasattr(response, 'content') else str(response)

        console.think(self.name, "验证代码正确性")
        return {"analysis": analysis, "code": code}
