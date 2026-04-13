# Multi-Agent ReAct 代码开发与审查迭代系统

## 项目简介

这是一个**多 Agent 智能协作代码开发系统**，演示如何利用多个专业 AI Agent 协同工作，自动完成代码开发任务。系统模拟软件团队的工作模式，让不同的 AI Agent 扮演不同角色，通过持续的思考-行动-观察-反馈循环，迭代优化直到产出高质量代码。

## 技术架构

### 1. LangChain 多模型封装

系统使用 LangChain 的 `ChatOpenAI` 接口封装两个 MiniMax-M2.7 模型：

```python
from src.models.llm_factory import LLMFactory

factory = LLMFactory(third_party_config, official_config)
llm = factory.get_llm("third_party")  # 或 "official"
```

### 2. ReAct Agent 架构

每个 Agent 都基于 **ReAct (Reasoning + Acting)** 模式，实现以下闭环：

```
Think (🟡) → Act (🔵) → Observe (🟢) → Feedback (🔴) → Think ...
```

### 3. 多 Agent 分工协作

| Agent | 职责 | 核心能力 |
|-------|------|---------|
| **Orchestrator** | 任务分解、协调流程 | 理解需求、规划步骤、循环控制 |
| **Coder** | 编写代码 | 生成代码、写测试、处理错误 |
| **Executor** | 运行验证 | 执行测试、报告结果、捕获错误 |
| **Reviewer** | 代码审查 | 质量评估、提出建议、判断通过 |

## 项目结构

```
MultiAgent_ReActAgent/
├── config/
│   └── settings.yaml          # API 配置
├── src/
│   ├── models/
│   │   └── llm_factory.py   # LangChain 模型工厂
│   ├── agents/
│   │   ├── base_agent.py     # ReAct Agent 基类
│   │   ├── coder_agent.py   # 编码 Agent
│   │   ├── reviewer_agent.py # 审查 Agent
│   │   ├── executor_agent.py# 执行 Agent
│   │   └── orchestrator_agent.py  # 编排 Agent
│   ├── tools/                # 工具集
│   ├── ui/                  # CLI 可视化
│   └── utils/               # 配置管理
├── workspace/               # 工作目录
│   └── todo_api.py         # 生成的 Todo REST API（756行，31测试全通过）
├── examples/
│   └── demo_run.py         # 演示入口
├── docs/                   # 设计文档
├── README.md
├── 操作指南.md
└── CLAUDE.md
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API

编辑 `config/settings.yaml`：

```yaml
third_party:
  api_key: "your-api-key"
  base_url: "https://api.example.com/v1"
  model_name: "MiniMax-M2.7"
```

### 3. 运行演示

```bash
python examples/demo_run.py
```

## 演示效果

```
🚀 Multi-Agent ReAct Todo REST API 开发演示

[00:31:51] THINK (Orchestrator): 🧠 任务分解: [{"step": 1, ...}]
[00:31:51] INFO: 任务已分解为 4 个子任务

📍 迭代 1/3
[00:32:39] THINK (Coder): 🧠 理解需求...
[00:32:39] ACT (Coder): ⚡ 调用LLM生成代码...
[00:35:07] ACT (Coder): ⚡ LLM返回响应长度: 31181 字符
[00:35:07] ACT (Coder): ⚡ 找到文件路径: workspace/todo_api.py
[00:35:07] SUCCESS: ✅ 文件创建成功: workspace/todo_api.py

📍 迭代 2/3
... (继续优化)
```

## 里程碑成果

### ✅ 已验证成功

| 项目 | 状态 | 说明 |
|------|------|------|
| 多模型封装 | ✅ | LangChain ChatOpenAI 接口正常工作 |
| ReAct 闭环 | ✅ | Think→Act→Observe→Feedback 正常流转 |
| 代码生成 | ✅ | 成功生成 756 行 Todo REST API |
| 单元测试 | ✅ | 31 个测试全部通过 |
| CLI 可视化 | ✅ | 颜色区分展示执行过程 |

### 📁 生成的代码

`workspace/todo_api.py` - 完整的 Todo REST API：
- 756 行代码
- 31 个单元测试全通过
- 支持 CRUD + 健康检查
- 使用 Flask + marshmallow

### ⚠️ 已知问题

1. **LLM 调用不稳定** - 有时会返回 `choices: null` 或超时
2. **每次迭代重新生成** - 不是增量改进，导致耗时且可能丢失之前的工作
3. **API 速率限制** - 频繁调用可能触发限制
4. **代码解析依赖格式** - 需要 LLM 输出特定格式才能正确解析

## 文档

- [操作指南.md](操作指南.md) - 详细操作指南
- [CLAUDE.md](CLAUDE.md) - 开发者说明

## 下一步改进

参见 [操作指南.md](操作指南.md#待办事项) 中的待办事项列表
