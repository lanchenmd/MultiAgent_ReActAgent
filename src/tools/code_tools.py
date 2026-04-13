"""代码相关工具集"""
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List
from .base_tool import BaseTool


class ReadFileTool(BaseTool):
    """读取文件内容"""

    name = "read_file"
    description = "读取文件内容"

    def execute(self, file_path: str, **kwargs) -> Dict[str, Any]:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            return {"success": True, "content": content, "file_path": file_path}
        except Exception as e:
            return {"success": False, "error": str(e), "file_path": file_path}


class WriteFileTool(BaseTool):
    """写入文件内容"""

    name = "write_file"
    description = "创建或覆盖文件内容"

    def execute(self, file_path: str, content: str, **kwargs) -> Dict[str, Any]:
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            return {"success": True, "file_path": file_path}
        except Exception as e:
            return {"success": False, "error": str(e), "file_path": file_path}


class EditFileTool(BaseTool):
    """编辑文件内容（精确替换）"""

    name = "edit_file"
    description = "替换文件中的特定内容"

    def execute(self, file_path: str, old_string: str, new_string: str, **kwargs) -> Dict[str, Any]:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            if old_string not in content:
                return {"success": False, "error": f"找不到指定内容: {old_string[:50]}...", "file_path": file_path}

            new_content = content.replace(old_string, new_string)

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(new_content)

            return {"success": True, "file_path": file_path}
        except Exception as e:
            return {"success": False, "error": str(e), "file_path": file_path}


class SearchCodeTool(BaseTool):
    """搜索代码内容"""

    name = "search_code"
    description = "在文件中搜索指定代码内容"

    def execute(self, pattern: str, file_path: str = None, **kwargs) -> Dict[str, Any]:
        try:
            results = []
            if file_path:
                paths = [file_path] if os.path.exists(file_path) else []
            else:
                paths = []
                for root, _, files in os.walk("."):
                    for f in files:
                        if f.endswith((".py", ".js", ".ts", ".java", ".cpp", ".c", ".go")):
                            paths.append(os.path.join(root, f))

            for path in paths:
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        for i, line in enumerate(f, 1):
                            if pattern in line:
                                results.append({"file": path, "line": i, "content": line.strip()})
                except:
                    pass

            return {"success": True, "results": results, "pattern": pattern}
        except Exception as e:
            return {"success": False, "error": str(e)}


class ListDirTool(BaseTool):
    """列出目录结构"""

    name = "list_dir"
    description = "列出目录内容"

    def execute(self, dir_path: str = ".", **kwargs) -> Dict[str, Any]:
        try:
            items = os.listdir(dir_path)
            return {"success": True, "items": items, "dir_path": dir_path}
        except Exception as e:
            return {"success": False, "error": str(e), "dir_path": dir_path}


class RunCommandTool(BaseTool):
    """执行命令（沙箱环境）"""

    name = "run_command"
    description = "执行命令行命令"

    def execute(self, command: str, cwd: str = ".", timeout: int = 30, **kwargs) -> Dict[str, Any]:
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "command": command
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Command timed out", "command": command}
        except Exception as e:
            return {"success": False, "error": str(e), "command": command}


class GetFileLineCountTool(BaseTool):
    """获取文件行数"""

    name = "get_line_count"
    description = "获取文件行数"

    def execute(self, file_path: str, **kwargs) -> Dict[str, Any]:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                line_count = sum(1 for _ in f)
            return {"success": True, "line_count": line_count, "file_path": file_path}
        except Exception as e:
            return {"success": False, "error": str(e), "file_path": file_path}


def get_all_tools() -> List[BaseTool]:
    """获取所有可用工具"""
    return [
        ReadFileTool(),
        WriteFileTool(),
        EditFileTool(),
        SearchCodeTool(),
        ListDirTool(),
        RunCommandTool(),
        GetFileLineCountTool(),
    ]


def get_tool_by_name(name: str) -> BaseTool:
    """根据名称获取工具"""
    tools = {tool.name: tool for tool in get_all_tools()}
    return tools.get(name)
