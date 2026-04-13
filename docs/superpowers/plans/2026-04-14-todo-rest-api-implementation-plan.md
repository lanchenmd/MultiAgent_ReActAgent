# Todo REST API 多Agent协作实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现一个展示多Agent协作和ReAct闭环的Todo REST API开发系统

**Architecture:**
- 使用 LangChain 的 ChatOpenAI 封装两个 MiniMax-M2.7 模型（官方/第三方）
- ReAct Agent 基类实现 think→act→observe→feedback 闭环
- Orchestrator 负责任务分解和协调，Coder/Executor/Reviewer 分工执行
- CLI 颜色输出可视化每个Agent的思考和行动过程

**Tech Stack:** Python 3.9+, Flask, LangChain, Pytest

---

## 文件结构

```
src/
├── models/
│   └── llm_factory.py          # 已有，LangChain模型工厂
├── agents/
│   ├── base_agent.py           # 已有，需增强ReAct闭环
│   ├── coder_agent.py          # 已有，需增强
│   ├── reviewer_agent.py       # 已有，需增强
│   ├── executor_agent.py       # 已有，需增强
│   └── orchestrator_agent.py   # 已有，需增强
├── tools/
│   ├── base_tool.py            # 已有
│   └── code_tools.py           # 已有，需增强
├── ui/
│   └── console_output.py       # 已有，CLI可视化
├── workflows/
│   └── code_development_flow.py # 已有，需适配
workspace/
├── app.py                      # Flask应用（Agent生成）
├── test_app.py                 # 单元测试（Agent生成）
├── requirements.txt            # 依赖（Agent生成）
└── TODO.md                    # API文档（Agent生成）
```

---

## 实现任务

### Task 1: 增强 ReAct Base Agent - 实现完整的思考-行动-观察-反馈闭环

**Files:**
- Modify: `src/agents/base_agent.py`

- [ ] **Step 1: 读取现有 base_agent.py 分析当前实现**

```python
# 当前实现的 think/act/observe/feedback 方法需要增强
# 需要让每个阶段都能调用工具并返回结构化结果
```

- [ ] **Step 2: 增强 ReActAgent 类，添加结构化闭环**

```python
class ReActAgent:
    """增强版 ReAct Agent - 实现完整的 think→act→observe→feedback→改进 闭环"""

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
```

- [ ] **Step 3: 更新 console_output.py 添加更多输出格式**

Run: `cat src/ui/console_output.py`
检查现有 OutputType 枚举，确保包含所有需要的状态类型

- [ ] **Step 4: 运行测试验证 base_agent 增强**

Run: `python -c "from src.agents.base_agent import ReActAgent; print('Import OK')"`
Expected: Import OK

- [ ] **Step 5: 提交更改**

```bash
git add src/agents/base_agent.py src/ui/console_output.py
git commit -m "feat: enhance ReActAgent with structured闭环"
```

---

### Task 2: 增强 Coder Agent - 专门的代码编写Agent

**Files:**
- Modify: `src/agents/coder_agent.py`

- [ ] **Step 1: 读取现有 coder_agent.py**

Run: `cat src/agents/coder_agent.py`

- [ ] **Step 2: 设计 Coder Agent 的系统提示词**

```python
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
```

- [ ] **Step 3: 增强 CoderAgent 类**

```python
class CoderAgent(ReActAgent):
    """代码编写Agent"""

    def __init__(self, name: str, llm: BaseChatModel, tools: List[BaseTool],
                 workspace: str = "./workspace"):
        super().__init__(name, "代码编写工程师", llm, tools,
                        system_prompt=CODER_SYSTEM_PROMPT)
        self.workspace = workspace
        os.makedirs(workspace, exist_ok=True)

    def write_code(self, requirement: str) -> str:
        """
        根据需求编写代码
        返回：文件路径
        """
        # Think
        thought = self.think(f"需求：{requirement}\n\n请分析需要创建哪些文件")

        # Act - 调用工具写文件
        # ... 调用 write_file 工具

        # 返回生成的文件路径
        return file_path

    def improve_code(self, code: str, feedback: str) -> str:
        """根据反馈改进代码"""
        context = f"当前代码：\n{code}\n\n反馈：{feedback}"
        return self.run_step(context)
```

- [ ] **Step 4: 运行导入测试**

Run: `python -c "from src.agents.coder_agent import CoderAgent; print('CoderAgent OK')"`
Expected: CoderAgent OK

- [ ] **Step 5: 提交更改**

```bash
git add src/agents/coder_agent.py
git commit -m "feat: enhance CoderAgent with Flask expertise"
```

---

### Task 3: 增强 Executor Agent - 代码执行和测试

**Files:**
- Modify: `src/agents/executor_agent.py`

- [ ] **Step 1: 读取现有 executor_agent.py**

Run: `cat src/agents/executor_agent.py`

- [ ] **Step 2: 设计 Executor Agent 的系统提示词**

```python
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
```

- [ ] **Step 3: 增强 ExecutorAgent 类**

```python
class ExecutorAgent(ReActAgent):
    """代码执行Agent"""

    def run_tests(self, test_file: str, coverage: bool = True) -> TestResult:
        """
        运行测试

        Returns:
            TestResult:
                - success: bool
                - passed: int
                - failed: int
                - coverage: float
                - output: str
                - errors: List[str]
        """
        cmd = f"cd {self.workspace} && python -m pytest {test_file} -v"
        if coverage:
            cmd += " --cov=app --cov-report=term"
        # 执行命令并返回结果
        ...

    def verify_code(self, code_file: str) -> VerificationResult:
        """验证代码能否正常导入和运行"""
        # 尝试导入模块
        # 尝试实例化Flask app
        ...
```

- [ ] **Step 4: 运行导入测试**

Run: `python -c "from src.agents.executor_agent import ExecutorAgent; print('ExecutorAgent OK')"`
Expected: ExecutorAgent OK

- [ ] **Step 5: 提交更改**

```bash
git add src/agents/executor_agent.py
git commit -m "feat: enhance ExecutorAgent with test execution"
```

---

### Task 4: 增强 Reviewer Agent - 代码审查

**Files:**
- Modify: `src/agents/reviewer_agent.py`

- [ ] **Step 1: 读取现有 reviewer_agent.py**

Run: `cat src/agents/reviewer_agent.py`

- [ ] **Step 2: 设计 Reviewer Agent 的系统提示词**

```python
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

你必须始终用中文回复，输出结构化的审查报告。
"""
```

- [ ] **Step 3: 增强 ReviewerAgent 类**

```python
class ReviewerAgent(ReActAgent):
    """代码审查Agent"""

    def review_code(self, code_file: str, requirement: str) -> ReviewResult:
        """
        审查代码

        Returns:
            ReviewResult:
                - passed: bool
                - issues: List[str]
                - suggestions: List[str]
                - score: float (0-10)
        """
        # 读取代码文件
        code = self.read_file(code_file)

        # Think: 分析代码质量
        thought = self.think(f"需求：{requirement}\n\n代码：\n{code}")

        # Act: 生成审查报告
        # ... 调用 LLM 生成结构化审查

        return ReviewResult(...)

    def check_coverage(self, coverage_report: str) -> bool:
        """检查测试覆盖率是否达标（>80%）"""
        # 解析覆盖率报告
        ...
```

- [ ] **Step 4: 运行导入测试**

Run: `python -c "from src.agents.reviewer_agent import ReviewerAgent; print('ReviewerAgent OK')"`
Expected: ReviewerAgent OK

- [ ] **Step 5: 提交更改**

```bash
git add src/agents/reviewer_agent.py
git commit -m "feat: enhance ReviewerAgent with structured review"
```

---

### Task 5: 增强 Orchestrator Agent - 任务编排和协调

**Files:**
- Modify: `src/agents/orchestrator_agent.py`

- [ ] **Step 1: 读取现有 orchestrator_agent.py**

Run: `cat src/agents/orchestrator_agent.py`

- [ ] **Step 2: 设计 Orchestrator Agent 的系统提示词**

```python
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
```

- [ ] **Step 3: 增强 OrchestratorAgent 类**

```python
class OrchestratorAgent(ReActAgent):
    """任务编排Agent"""

    def __init__(self, name: str, llm: BaseChatModel, max_iterations: int = 5):
        super().__init__(name, "任务编排师", llm, [],
                        system_prompt=ORCHESTRATOR_SYSTEM_PROMPT)
        self.max_iterations = max_iterations
        self.coder = None
        self.reviewer = None
        self.executor = None

    def set_agents(self, coder, reviewer, executor):
        """设置子Agent"""
        self.coder = coder
        self.reviewer = reviewer
        self.executor = executor

    def run(self, task: str) -> Dict[str, Any]:
        """运行完整的开发流程"""
        result = {
            "task": task,
            "iterations": 0,
            "success": False,
            "history": []
        }

        for i in range(self.max_iterations):
            result["iterations"] = i + 1

            # 1. Coder 编写代码
            code_result = self.coder.write_code(task)

            # 2. Executor 执行测试
            exec_result = self.executor.run_tests("test_app.py")

            # 3. Reviewer 审查
            review_result = self.reviewer.review_code("app.py", task)

            # 4. 判断是否完成
            if review_result.passed and exec_result.success:
                result["success"] = True
                break

            # 5. 收集反馈，准备下一次迭代
            task = f"{task}\n\n之前的反馈：{review_result.issues}\n{exec_result.errors}"
            result["history"].append({
                "iteration": i + 1,
                "code": code_result,
                "execution": exec_result,
                "review": review_result
            })

        return result
```

- [ ] **Step 4: 运行导入测试**

Run: `python -c "from src.agents.orchestrator_agent import OrchestratorAgent; print('OrchestratorAgent OK')"`
Expected: OrchestratorAgent OK

- [ ] **Step 5: 提交更改**

```bash
git add src/agents/orchestrator_agent.py
git commit -m "feat: enhance OrchestratorAgent with workflow coordination"
```

---

### Task 6: 创建 Todo REST API 示例代码（供演示）

**Files:**
- Create: `workspace/demo_app.py` - 演示用的完整Flask应用

- [ ] **Step 1: 创建完整的 Todo REST API 示例**

```python
"""
Todo REST API - 展示用
Flask应用，提供待办事项的CRUD操作
"""
from flask import Flask, jsonify, request
from datetime import datetime
from typing import Optional, List

app = Flask(__name__)

# 内存存储
todos = []
next_id = 1

# ============ 工具函数 ============

def find_todo(todo_id: int) -> Optional[dict]:
    """根据ID查找待办事项"""
    for todo in todos:
        if todo["id"] == todo_id:
            return todo
    return None

def validate_todo_data(data: dict) -> tuple[bool, str]:
    """验证待办事项数据"""
    if "title" not in data or not data["title"].strip():
        return False, "title字段必填且不能为空"
    if "completed" in data and not isinstance(data["completed"], bool):
        return False, "completed必须是布尔值"
    return True, ""

# ============ 路由 ============

@app.route("/health", methods=["GET"])
def health_check():
    """健康检查"""
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})

@app.route("/todos", methods=["GET"])
def get_todos():
    """获取所有待办事项"""
    return jsonify({"todos": todos, "count": len(todos)})

@app.route("/todos/<int:todo_id>", methods=["GET"])
def get_todo(todo_id: int):
    """获取单个待办事项"""
    todo = find_todo(todo_id)
    if not todo:
        return jsonify({"error": "not_found", "message": f"待办事项 {todo_id} 不存在"}), 404
    return jsonify(todo)

@app.route("/todos", methods=["POST"])
def create_todo():
    """创建待办事项"""
    global next_id

    data = request.get_json()
    if not data:
        return jsonify({"error": "bad_request", "message": "请求体不能为空"}), 400

    valid, msg = validate_todo_data(data)
    if not valid:
        return jsonify({"error": "validation_error", "message": msg}), 400

    todo = {
        "id": next_id,
        "title": data["title"].strip(),
        "description": data.get("description", ""),
        "completed": data.get("completed", False),
        "created_at": datetime.now().isoformat()
    }
    todos.append(todo)
    next_id += 1

    return jsonify(todo), 201

@app.route("/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id: int):
    """更新待办事项"""
    todo = find_todo(todo_id)
    if not todo:
        return jsonify({"error": "not_found", "message": f"待办事项 {todo_id} 不存在"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "bad_request", "message": "请求体不能为空"}), 400

    if "title" in data:
        if not data["title"].strip():
            return jsonify({"error": "validation_error", "message": "title不能为空"}), 400
        todo["title"] = data["title"].strip()

    if "description" in data:
        todo["description"] = data["description"]

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            return jsonify({"error": "validation_error", "message": "completed必须是布尔值"}), 400
        todo["completed"] = data["completed"]

    return jsonify(todo)

@app.route("/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id: int):
    """删除待办事项"""
    global todos
    todo = find_todo(todo_id)
    if not todo:
        return jsonify({"error": "not_found", "message": f"待办事项 {todo_id} 不存在"}), 404

    todos = [t for t in todos if t["id"] != todo_id]
    return jsonify({"message": f"待办事项 {todo_id} 已删除"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
```

- [ ] **Step 2: 创建单元测试文件**

```python
"""
Todo REST API 单元测试
"""
import pytest
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from demo_app import app

@pytest.fixture
def client():
    """创建测试客户端"""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def sample_todo(client):
    """创建示例待办事项"""
    response = client.post("/todos", json={
        "title": "测试待办",
        "description": "测试描述"
    })
    return response.get_json()

class TestHealthCheck:
    """健康检查测试"""

    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "ok"
        assert "timestamp" in data

class TestCreateTodo:
    """创建待办事项测试"""

    def test_create_todo_success(self, client):
        response = client.post("/todos", json={
            "title": "新待办",
            "description": "描述"
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data["title"] == "新待办"
        assert data["completed"] is False

    def test_create_todo_missing_title(self, client):
        response = client.post("/todos", json={"description": "描述"})
        assert response.status_code == 400
        assert "title" in response.get_json()["message"]

    def test_create_todo_empty_title(self, client):
        response = client.post("/todos", json={"title": "   "})
        assert response.status_code == 400

class TestGetTodos:
    """获取待办事项测试"""

    def test_get_all_todos(self, client):
        response = client.get("/todos")
        assert response.status_code == 200
        data = response.get_json()
        assert "todos" in data
        assert "count" in data

    def test_get_todo_by_id(self, client, sample_todo):
        todo_id = sample_todo["id"]
        response = client.get(f"/todos/{todo_id}")
        assert response.status_code == 200
        assert response.get_json()["id"] == todo_id

    def test_get_todo_not_found(self, client):
        response = client.get("/todos/99999")
        assert response.status_code == 404

class TestUpdateTodo:
    """更新待办事项测试"""

    def test_update_todo(self, client, sample_todo):
        todo_id = sample_todo["id"]
        response = client.put(f"/todos/{todo_id}", json={
            "title": "更新后的标题",
            "completed": True
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data["title"] == "更新后的标题"
        assert data["completed"] is True

class TestDeleteTodo:
    """删除待办事项测试"""

    def test_delete_todo(self, client, sample_todo):
        todo_id = sample_todo["id"]
        response = client.delete(f"/todos/{todo_id}")
        assert response.status_code == 200

        # 验证已删除
        response = client.get(f"/todos/{todo_id}")
        assert response.status_code == 404
```

- [ ] **Step 3: 创建 requirements.txt**

```text
Flask==3.0.0
pytest==7.4.3
pytest-cov==4.1.0
```

- [ ] **Step 4: 创建 API 文档**

```markdown
# Todo REST API 文档

## 基础信息
- 基础URL: `http://localhost:5000`
- 数据格式: JSON

## API 端点

### 健康检查
- `GET /health` - 返回服务状态

### 待办事项
- `GET /todos` - 获取所有待办事项
- `GET /todos/{id}` - 获取单个待办事项
- `POST /todos` - 创建待办事项
- `PUT /todos/{id}` - 更新待办事项
- `DELETE /todos/{id}` - 删除待办事项

## 示例

### 创建待办事项
```bash
curl -X POST http://localhost:5000/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "买牛奶", "description": "早餐用"}'
```

### 获取所有待办事项
```bash
curl http://localhost:5000/todos
```
```

- [ ] **Step 5: 提交更改**

```bash
git add workspace/demo_app.py workspace/test_demo_app.py workspace/requirements.txt workspace/TODO.md
git commit -m "feat: add Todo REST API demo implementation"
```

---

### Task 7: 更新演示脚本 - 展示多Agent协作

**Files:**
- Modify: `examples/demo_run.py`

- [ ] **Step 1: 重写 demo_run.py 展示完整流程**

```python
#!/usr/bin/env python3
"""
多Agent协作演示 - Todo REST API开发

展示：
1. LangChain封装多个MiniMax模型
2. Agent的思考-行动-观察-反馈闭环
3. 多Agent分工协作
4. CLI颜色输出可视化
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.llm_factory import LLMFactory
from src.agents.coder_agent import CoderAgent
from src.agents.reviewer_agent import ReviewerAgent
from src.agents.executor_agent import ExecutorAgent
from src.agents.orchestrator_agent import OrchestratorAgent
from src.ui.console_output import console

def main():
    console.section("🚀 Multi-Agent ReAct Todo REST API 开发演示")

    # 1. 初始化模型工厂（LangChain封装）
    config = {
        "third_party": {
            "api_key": os.getenv("THIRD_PARTY_API_KEY", ""),
            "base_url": os.getenv("THIRD_PARTY_BASE_URL", ""),
            "model_name": "MiniMax-M2.7"
        },
        "official": {
            "api_key": os.getenv("OFFICIAL_API_KEY", ""),
            "base_url": os.getenv("OFFICIAL_BASE_URL", ""),
            "model_name": "MiniMax-M2.7"
        }
    }

    factory = LLMFactory(config["third_party"], config["official"])

    # 2. 创建Agent团队
    coder = CoderAgent(
        name="Coder",
        llm=factory.get_llm("third_party"),
        workspace="./workspace"
    )

    executor = ExecutorAgent(
        name="Executor",
        llm=factory.get_llm("third_party"),
        workspace="./workspace"
    )

    reviewer = ReviewerAgent(
        name="Reviewer",
        llm=factory.get_llm("official"),
        workspace="./workspace"
    )

    orchestrator = OrchestratorAgent(
        name="Orchestrator",
        llm=factory.get_llm("official"),
        max_iterations=3
    )
    orchestrator.set_agents(coder, reviewer, executor)

    # 3. 定义任务
    task = "开发一个Todo REST API，支持创建、查询、更新、删除待办事项"

    # 4. 运行开发流程
    console.info(f"📋 任务：{task}")
    result = orchestrator.run(task)

    # 5. 输出结果
    console.section("📊 执行结果")
    print(f"迭代次数: {result['iterations']}")
    print(f"任务状态: {'✅ 成功' if result['success'] else '❌ 失败'}")

if __name__ == "__main__":
    main()
```

- [ ] **Step 2: 测试demo脚本导入**

Run: `python -c "from examples.demo_run import main; print('Demo script OK')"`
Expected: Demo script OK

- [ ] **Step 3: 提交更改**

```bash
git add examples/demo_run.py
git commit -m "feat: update demo script for Todo REST API"
```

---

### Task 8: 验证完整工作流

**Files:**
- Test: `workspace/demo_app.py`, `workspace/test_demo_app.py`

- [ ] **Step 1: 安装依赖并运行测试**

Run: `cd workspace && pip install -q Flask pytest pytest-cov && python -m pytest test_demo_app.py -v --tb=short`
Expected: 所有测试通过

- [ ] **Step 2: 验证Flask服务能启动**

Run: `cd workspace && timeout 5 python demo_app.py || true`
Expected: 服务启动信息，不报错误

- [ ] **Step 3: 最终检查所有文件**

Run: `ls -la workspace/`
Expected: 包含 app.py, test_app.py, requirements.txt, TODO.md

- [ ] **Step 4: 提交最终状态**

```bash
git add -A
git commit -m "feat: complete Todo REST API multi-agent demo"
```

---

## 验收检查清单

完成所有Task后，验证：

- [ ] `python examples/demo_run.py` 能正常运行（需要API Key）
- [ ] `python workspace/demo_app.py` Flask服务能启动
- [ ] `pytest workspace/test_demo_app.py -v` 所有测试通过
- [ ] CLI输出正确显示：🟡Think/🔵Act/🟢Observe/🔴Feedback
- [ ] 两个模型（官方/第三方）正确切换

---

## 后续扩展

如果未来需要扩展：
- Task 9: 添加数据持久化（SQLite）
- Task 10: 添加认证机制
- Task 11: 集成到实际项目中
