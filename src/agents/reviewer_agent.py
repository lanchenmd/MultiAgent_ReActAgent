"""Reviewer Agent - 负责代码审查"""
from typing import List, Dict, Any, Optional
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from .base_agent import ReActAgent
from ..tools.base_tool import BaseTool
from ..ui.console_output import console

REVIEWER_SYSTEM_PROMPT = """你是一个专业的代码审查工程师。

你的职责：
1. 审查代码质量和最佳实践
2. 检查测试覆盖率是否达标
3. 发现潜在bug和安全问题
4. 提供具体、可操作的改进建议

审查标准：
- 代码可读性和可维护性
- 输入验证和错误处理
- 测试覆盖率和测试质量
- API设计合理性

你必须始终用中文回复，输出结构化的审查报告。"""


class ReviewResult:
    """审查结果"""

    def __init__(
        self,
        passed: bool,
        issues: List[str] = None,
        suggestions: List[str] = None,
        rating: int = 0,
    ):
        self.passed = passed
        self.issues = issues or []
        self.suggestions = suggestions or []
        self.rating = rating  # 1-10

    @property
    def score(self) -> float:
        """返回评分（0-10），兼容旧API"""
        return float(self.rating)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "passed": self.passed,
            "issues": self.issues,
            "suggestions": self.suggestions,
            "rating": self.rating,
            "score": self.score,
        }

    def __str__(self) -> str:
        if self.passed:
            return f"✅ 审查通过 (评分: {self.rating}/10)"
        else:
            return f"❌ 审查未通过 (评分: {self.rating}/10)\n问题: {', '.join(self.issues)}"


class ReviewerAgent(ReActAgent):
    """代码审查Agent"""

    def __init__(
        self,
        name: str = "Reviewer",
        llm: BaseChatModel = None,
        tools: List[BaseTool] = None,
    ):
        system_prompt = """你是一个严格的代码审查员（Code Reviewer）。
你的职责是审查代码质量，发现问题并提出改进建议。

审查维度：
1. 正确性 - 代码是否正确实现了需求？
2. 性能 - 是否有性能问题？
3. 安全 - 是否有安全隐患？
4. 可读性 - 代码是否易读？
5. 边界情况 - 是否处理了边界情况？

你必须用中文回复。"""

        super().__init__(
            name=name,
            role="代码审查员",
            llm=llm,
            tools=tools or [],
            system_prompt=system_prompt,
        )

    def review_code_content(self, code: str, requirement: str = "") -> ReviewResult:
        """
        审查代码内容

        Args:
            code: 要审查的代码内容
            requirement: 原始需求

        Returns:
            ReviewResult: 审查结果
        """
        prompt = f"""请审查以下代码：

代码：
```{code}```

需求：{requirement}

请从以下几个方面进行审查：
1. 正确性 - 代码是否正确实现了需求？
2. 性能 - 是否有性能问题？
3. 安全 - 是否有安全隐患？
4. 可读性 - 代码是否易读？
5. 边界情况 - 是否处理了边界情况？

请用JSON格式回复：
{{
  "passed": true/false,  // 是否通过审查
  "rating": 1-10,         // 代码评分
  "issues": ["问题1", "问题2"],  // 发现的问题列表
  "suggestions": ["建议1", "建议2"]  // 改进建议
}}

只有当代码质量达到7分以上，且没有严重问题时，才应该passed=true。"""

        response = self.llm.invoke([SystemMessage(content=self.system_prompt), HumanMessage(content=prompt)])
        review_response = response.content if hasattr(response, 'content') else str(response)

        console.think(self.name, "分析代码中...")

        # 解析响应
        try:
            import json
            start = review_response.find('{')
            end = review_response.rfind('}') + 1
            if start != -1 and end != 0:
                result_dict = json.loads(review_response[start:end])
                result = ReviewResult(
                    passed=result_dict.get("passed", False),
                    issues=result_dict.get("issues", []),
                    suggestions=result_dict.get("suggestions", []),
                    rating=result_dict.get("rating", 5),
                )
            else:
                result = ReviewResult(passed=False, issues=["无法解析审查结果"], rating=3)
        except Exception as e:
            result = ReviewResult(passed=False, issues=[f"解析错误: {str(e)}"], rating=3)

        console.feedback(self.name, str(result))
        return result

    def review_file(self, file_path: str, requirement: str = "") -> ReviewResult:
        """审查文件"""
        if "read_file" not in self.tools:
            return ReviewResult(passed=False, issues=["没有ReadFileTool可用"], rating=0)

        tool = self.tools["read_file"]
        result = tool.execute(file_path=file_path)

        if not result.get("success"):
            return ReviewResult(passed=False, issues=[f"读取文件失败: {result.get('error')}"], rating=0)

        code = result.get("content", "")
        console.act(self.name, f"读取文件: {file_path} ({len(code)} 字符)")
        return self.review_code_content(code, requirement)

    def generate_review_report(self, result: ReviewResult, file_path: str = "") -> str:
        """生成审查报告"""
        prompt = f"""代码审查报告

文件：{file_path}
通过：{'是' if result.passed else '否'}
评分：{result.rating}/10

问题列表：
{chr(10).join('- ' + issue for issue in result.issues) if result.issues else '无'}

改进建议：
{chr(10).join('- ' + suggestion for suggestion in result.suggestions) if result.suggestions else '无'}

请将以上内容整理成一份清晰的审查报告。"""

        response = self.llm.invoke([SystemMessage(content=self.system_prompt), HumanMessage(content=prompt)])
        report = response.content if hasattr(response, 'content') else str(response)
        return report

    def check_coverage(self, coverage_report: str) -> bool:
        """
        检查测试覆盖率是否达标（>80%）

        Args:
            coverage_report: 覆盖率报告内容，可以是：
                - 百分比格式：如 "85%"、"85.5%"
                - 详细格式：如 "Lines: 80/100 (80%)"、"Statements: 150/200 (75%)"
                - JSON格式：如 {"total": {"pct": 85}}
                - Coverage.py输出格式

        Returns:
            bool: 覆盖率是否达到80%以上
        """
        import re
        import json

        console.think(self.name, "分析覆盖率报告...")

        coverage_percent = 0.0

        # 尝试解析不同格式的覆盖率报告
        try:
            # JSON格式: {"total": {"pct": 85}} 或 {"pct": 85}
            if coverage_report.strip().startswith('{'):
                data = json.loads(coverage_report)
                if "total" in data and isinstance(data["total"], dict):
                    coverage_percent = float(data["total"].get("pct", 0))
                elif "pct" in data:
                    coverage_percent = float(data.get("pct", 0))
                else:
                    # 尝试在JSON中查找任何百分比字段
                    coverage_percent = float(data.get("coverage", data.get("percent", 0)))
            else:
                # 文本格式: 尝试匹配多种模式
                text = coverage_report.strip()

                # 模式1: 85% 或 85.5%
                match = re.search(r'(\d+(?:\.\d+)?)\s*%', text)
                if match:
                    coverage_percent = float(match.group(1))
                else:
                    # 模式2: Lines: 80/100 (80%)
                    match = re.search(r'\((\d+(?:\.\d+)?)\s*%\)', text)
                    if match:
                        coverage_percent = float(match.group(1))
                    else:
                        # 模式3: 80/100 格式
                        match = re.search(r'(\d+)/(\d+)', text)
                        if match:
                            covered = float(match.group(1))
                            total = float(match.group(2))
                            if total > 0:
                                coverage_percent = (covered / total) * 100

        except Exception as e:
            console.feedback(self.name, f"解析覆盖率报告失败: {str(e)}")
            return False

        passed = coverage_percent > 80
        console.feedback(
            self.name,
            f"覆盖率: {coverage_percent:.1f}% ({'达标 >80%' if passed else '未达标 <=80%'})"
        )
        return passed

    def review_code(self, code_file: str, requirement: str) -> ReviewResult:
        """
        审查代码文件（基于文件路径）

        Args:
            code_file: 代码文件路径
            requirement: 原始需求

        Returns:
            ReviewResult: 审查结果
        """
        # 读取代码文件
        if "read_file" not in self.tools:
            return ReviewResult(passed=False, issues=["没有ReadFileTool可用"], rating=0)

        tool = self.tools["read_file"]
        result = tool.execute(file_path=code_file)

        if not result.get("success"):
            return ReviewResult(passed=False, issues=[f"读取文件失败: {result.get('error')}"], rating=0)

        code = result.get("content", "")
        console.act(self.name, f"读取文件: {code_file} ({len(code)} 字符)")

        # Think: 分析代码质量
        thought = self.think(f"需求：{requirement}\n\n代码：\n{code}")

        # 使用已有的review_code方法（接收代码内容）
        return self.review_code_content(code, requirement)
