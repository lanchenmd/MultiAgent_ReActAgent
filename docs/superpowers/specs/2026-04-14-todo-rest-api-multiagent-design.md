# Todo REST API 多Agent协作开发设计

**日期**: 2026-04-14
**项目**: Multi-Agent ReAct 代码开发与审查迭代系统
**目标**: 展示多Agent协作完成有实际意义的REST API开发任务

---

## 1. 概述

通过多Agent协作开发一个 Todo REST API，展示：
- LangChain 对多个 MiniMax-M2.7 模型的封装
- Agent 的思考-行动-观察-反馈（ReAct）闭环
- 多Agent分工协作：Orchestrator 编排、Coder 编码、Executor 执行、Reviewer 审查

**技术栈**: Flask（轻量、代码量适中、适合演示）

---

## 2. 整体架构

### 2.1 Agent 分工

| Agent | 使用模型 | 职责 |
|-------|---------|------|
| Orchestrator | official | 需求分析、任务分解、协调其他Agent、判断完成 |
| Coder | third_party | 编写代码、编写测试、编写依赖文件 |
| Executor | third_party | 创建环境、安装依赖、执行测试 |
| Reviewer | official | 代码质量审查、测试覆盖率检查、输出改进建议 |

### 2.2 LangChain 多模型封装

保持现有 `LLMFactory` 设计：

```python
factory = LLMFactory(third_party_config, official_config)
orchestrator_llm = factory.get_llm("official")   # 官方用于规划/审查
coder_llm = factory.get_llm("third_party")       # 第三方用于执行
executor_llm = factory.get_llm("third_party")    # 第三方用于执行
reviewer_llm = factory.get_llm("official")        # 官方用于审查
```

---

## 3. ReAct 闭环体现

### 3.1 每个Agent的闭环

```
Think  → 分析当前状态，决定下一步行动
Act    → 执行工具或生成回复
Observe → 分析行动结果
Feedback → 判断是否需要改进
         ↓ (如需改进)
Think  → 改进后的思考
```

### 3.2 Coder Agent 详细示例

```
迭代场景：为 POST /todos 端点添加输入验证

Think:  "需要创建POST端点创建待办事项，必须验证title字段不为空"
Act:    "调用 write_code 工具，写入 app.py 中的路由代码"
Observe: "代码已写入文件，检查是否包含必要验证"
Feedback: "发现问题 - 缺少 title 字段非空验证"
         ↓
Think:  "需要添加 if not title: return error 的验证逻辑"
Act:    "更新代码添加输入验证"
Observe: "验证逻辑已添加，代码包含错误处理"
Feedback: "通过验证，可以继续下一个端点"
```

---

## 4. 完整开发流程

### 4.1 迭代计划（最多5轮）

| 迭代 | Coder 产出 | Executor 验证 | Reviewer 审查 |
|------|-----------|--------------|--------------|
| 1 | 项目结构 + 基础Flask框架 + requirements.txt | 能启动服务 | 代码结构规范 |
| 2 | GET /todos 和 POST /todos | 测试 CRUD 基本功能 | 数据验证逻辑 |
| 3 | PUT /todos/{id} 和 DELETE /todos/{id} | 测试所有路由 | 错误处理 |
| 4 | 添加单元测试 | 测试覆盖率 > 80% | 测试质量 |
| 5 | 完善文档和错误信息 | 全部通过 | 最终审查通过 |

### 4.2 工作流状态机

```
Orchestrator 分析任务
       ↓
  任务分解
       ↓
Coder 编写代码 → Executor 执行 → Reviewer 审查
       ↓              ↓             ↓
   继续编写 ←←←←←← 失败 ←←←←← 改进建议
       ↓
   审查通过？ ──否→ 继续迭代
       ↓是
   任务完成
```

---

## 5. API 设计

### 5.1 Todo 数据模型

```python
{
    "id": int,           # 唯一标识
    "title": str,         # 待办事项标题（必填）
    "description": str,   # 详细描述（可选）
    "completed": bool,   # 完成状态，默认 False
    "created_at": str    # 创建时间 ISO 格式
}
```

### 5.2 API 端点

| 方法 | 路径 | 说明 |
|-----|------|-----|
| GET | /todos | 获取所有待办事项 |
| GET | /todos/{id} | 获取单个待办事项 |
| POST | /todos | 创建待办事项 |
| PUT | /todos/{id} | 更新待办事项 |
| DELETE | /todos/{id} | 删除待办事项 |
| GET | /health | 健康检查 |

### 5.3 错误响应格式

```json
{
    "error": "错误类型",
    "message": "详细错误信息"
}
```

---

## 6. CLI 可视化

### 6.1 输出颜色约定

- 🟡 黄色 (THINK): Agent 的推理过程
- 🔵 蓝色 (ACT): 执行的动作
- 🟢 绿色 (OBSERVE): 观察到的结果
- 🔴 红色 (FEEDBACK): 反馈意见
- ⚪ 灰色 (WAITING): 等待状态

### 6.2 迭代示例输出

```
═══════════════════════════════════════════════════════
📍 迭代 1/5: 基础框架
═══════════════════════════════════════════════════════

🟡 Orchestrator: 分析任务 - 需要创建一个Todo REST API
🔵 Orchestrator: 分解任务 → [Coder] 创建项目结构

🟡 Coder: 思考需要创建哪些文件...
🔵 Coder: 写入 workspace/app.py
🔵 Coder: 写入 workspace/requirements.txt
🟢 Executor: 创建虚拟环境成功
🟢 Executor: 安装依赖成功
🟢 Executor: 启动Flask服务成功

🟡 Reviewer: 检查代码结构...
🔴 Reviewer: 发现问题 - 缺少 __init__.py
🔴 Reviewer: 建议 - 添加项目初始化文件

═══════════════════════════════════════════════════════
📍 迭代 2/5: 实现基本CRUD
═══════════════════════════════════════════════════════
...
```

---

## 7. 产出文件结构

```
workspace/
├── app.py              # Flask 应用主文件
├── test_app.py         # 单元测试文件
├── requirements.txt    # Python 依赖
├── TODO.md            # API 文档
└── .venv/             # 虚拟环境（运行时创建）
```

---

## 8. 实现要点

### 8.1 Agent 提示词设计

**Orchestrator 提示词**:
- 分析用户需求
- 将任务分解为可执行的子任务
- 协调 Coder、Executor、Reviewer 的工作顺序
- 判断何时任务完成

**Coder 提示词**:
- 理解需求编写代码
- 包含输入验证
- 编写可测试的代码
- 添加必要的错误处理

**Executor 提示词**:
- 执行 Python 代码和测试
- 验证代码能否正常运行
- 报告执行结果和错误

**Reviewer 提示词**:
- 检查代码质量
- 验证测试覆盖率
- 提供具体的改进建议

### 8.2 工具定义

每个 Agent 可使用的工具：

**Coder 工具**:
- `write_file(path, content)` - 写入文件
- `read_file(path)` - 读取文件
- `edit_file(path, old, new)` - 编辑文件

**Executor 工具**:
- `run_command(cmd)` - 执行命令行
- `run_python(code)` - 执行 Python 代码
- `run_tests()` - 运行单元测试

**Reviewer 工具**:
- `read_file(path)` - 读取代码文件
- `check_syntax(path)` - 检查语法
- `check_style(path)` - 检查代码风格

---

## 9. 验收标准

- [ ] Flask 服务能正常启动
- [ ] 所有 5 个 API 端点正常工作
- [ ] 单元测试覆盖率 > 80%
- [ ] 所有测试通过
- [ ] CLI 输出清晰展示 ReAct 闭环
- [ ] 多模型切换正确（官方/第三方）

---

## 10. 后续扩展

- 添加数据持久化（SQLite）
- 添加认证机制
- 添加日志记录
- 部署到云平台
