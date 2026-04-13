"""Coder Agent - 负责代码编写"""
import os
import sys
from typing import List, Dict, Any
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from .base_agent import ReActAgent
from ..tools.base_tool import BaseTool
from ..ui.console_output import console


CODER_SYSTEM_PROMPT = """你是一个专业的Python后端开发工程师。

你的职责：
1. 根据需求编写高质量的Python代码
2. 编写完整的单元测试
3. 确保代码包含适当的错误处理和输入验证
4. 遵循PEP 8代码风格

当你编写Flask REST API时：
- 使用蓝图(Blueprint)组织路由
- 使用marshmallow或pydantic进行数据验证
- 添加适当的HTTP状态码
- 包含API文档字符串

你必须始终用中文回复。
"""


class CoderAgent(ReActAgent):
    """代码编写Agent"""

    def __init__(self, name: str, llm: BaseChatModel, tools: List[BaseTool],
                 workspace: str = "./workspace"):
        super().__init__(name, "代码编写工程师", llm, tools,
                        system_prompt=CODER_SYSTEM_PROMPT)
        self.workspace = workspace
        os.makedirs(workspace, exist_ok=True)

    def understand_requirement(self, task: str) -> str:
        """理解需求"""
        prompt = f"""任务：{task}

请详细分析这个任务：
1. 需要实现什么功能？
2. 使用什么编程语言？
3. 有什么特殊要求？

用中文回答。"""

        response = self.llm.invoke([SystemMessage(content=self.system_prompt), HumanMessage(content=prompt)])
        understanding = response.content if hasattr(response, 'content') else str(response)

        console.think(self.name, f"理解需求: {understanding[:100]}...")
        return understanding

    def write_code(self, requirement: str) -> str:
        """编写代码"""
        if "write_file" not in self.tools:
            return "没有WriteFileTool可用"

        tool = self.tools["write_file"]

        prompt = f"""需求：{requirement}

请编写满足这个需求的Python代码。
请用以下格式输出：
```
workspace/文件名.py
```python
# 你的代码
```

文件路径格式：workspace/文件名.py
代码要完整、可运行，包含必要的单元测试。"""

        console.act(self.name, "调用LLM生成代码...")
        sys.stdout.flush()

        max_retries = 3
        last_error = None
        for attempt in range(max_retries):
            try:
                response = self.llm.invoke([SystemMessage(content=self.system_prompt), HumanMessage(content=prompt)])
                break
            except Exception as e:
                last_error = e
                console.act(self.name, f"LLM调用失败 (尝试 {attempt+1}/{max_retries}): {str(e)[:100]}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(2)
                else:
                    console.error(self.name, f"LLM调用最终失败: {last_error}")
                    return f"LLM调用失败: {last_error}"

        console.act(self.name, "LLM调用完成")
        sys.stdout.flush()
        code_response = response.content if hasattr(response, 'content') else str(response)
        console.act(self.name, f"LLM返回响应长度: {len(code_response)} 字符")
        sys.stdout.flush()

        import re

        # 提取文件路径
        file_path_match = re.search(r'(workspace/[a-zA-Z0-9_/]+\.py|\./[a-zA-Z0-9_/]+\.py)', code_response)
        if file_path_match:
            file_path = file_path_match.group(1)
            console.act(self.name, f"找到文件路径: {file_path}")
        else:
            file_path = "workspace/todo_api.py"
            console.act(self.name, f"未找到路径，使用默认: {file_path}")

        # 提取代码
        code_patterns = [
            r'```python\s*(.*?)```',
            r'```py\s*(.*?)```',
        ]

        code = None
        for i, pattern in enumerate(code_patterns):
            match = re.search(pattern, code_response, re.DOTALL)
            if match:
                code = match.group(1).strip()
                if code:
                    console.act(self.name, f"模式 {i+1} 匹配成功，代码长度: {len(code)}")
                    break

        if code:
            console.act(self.name, f"写入文件: {file_path}")
            sys.stdout.flush()
            result = tool.execute(file_path=file_path, content=code)
            if result.get("success"):
                console.success(f"文件创建成功: {file_path}")
                return f"代码已写入 {file_path}"
            else:
                console.error(f"文件创建失败: {result.get('error')}")
                return f"文件创建失败: {result.get('error')}"

        console.error(f"无法解析代码响应")
        return "无法解析代码响应"

    def fix_code(self, feedback: str, file_path: str) -> str:
        """根据反馈修复代码"""
        if "read_file" not in self.tools:
            return "没有ReadFileTool可用"

        tool = self.tools["read_file"]
        result = tool.execute(file_path=file_path)

        if not result.get("success"):
            return f"读取文件失败: {result.get('error')}"

        current_code = result.get("content", "")

        prompt = f"""当前代码（文件：{file_path}）：
{current_code}

反馈意见：
{feedback}

请修复代码中的问题。输出格式：
1. 首先给出修改说明
2. 然后给出完整的新代码

只输出修改后的完整代码，不要解释。"""

        response = self.llm.invoke([SystemMessage(content=self.system_prompt), HumanMessage(content=prompt)])
        fix_response = response.content if hasattr(response, 'content') else str(response)

        # 提取新代码
        lines = fix_response.split('\n')
        code_lines = []
        in_code_block = False

        for line in lines:
            if '```' in line:
                in_code_block = not in_code_block
            elif in_code_block:
                code_lines.append(line)

        if code_lines:
            new_code = '\n'.join(code_lines)
            console.act(self.name, f"修复文件: {file_path}")
            write_tool = self.tools.get("write_file")
            if write_tool:
                result = write_tool.execute(file_path=file_path, content=new_code)
                if result.get("success"):
                    console.success(f"代码修复成功: {file_path}")
                    return f"代码已修复并写入 {file_path}"

        return "无法解析修复响应"

    def improve_code(self, code: str, feedback: str) -> str:
        """根据反馈改进代码"""
        context = f"当前代码：\n{code}\n\n反馈：{feedback}"
        return self.run_step(context)
