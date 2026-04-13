# Multi-Agent ReAct 代码开发与审查迭代系统

## 项目概述

这是一个展示多个Agent协作完成代码开发任务的演示系统。系统使用LangChain封装两个MiniMax-M2.7模型（第三方API + 官方API），通过Orchestrator协调Coder、Reviewer、Executor三个专业Agent，实现完整的思考-行动-观察-反馈闭环。

## 核心特性

1. **LangChain模型封装**: 使用`ChatOpenAI`接口封装两个MiniMax模型
2. **ReAct Agent**: 实现Think → Act → Observe → Feedback 完整闭环
3. **多Agent协作**: Orchestrator分解任务，协调子Agent工作
4. **CLI可视化**: 颜色区分展示每个Agent的执行过程

## 项目结构

```
├── config/
│   └── settings.yaml          # API配置
├── src/
│   ├── main.py                # 主入口
│   ├── models/
│   │   └── llm_factory.py     # LangChain模型工厂
│   ├── agents/
│   │   ├── base_agent.py      # ReAct Agent基类
│   │   ├── coder_agent.py     # 编码Agent
│   │   ├── reviewer_agent.py   # 审查Agent
│   │   ├── executor_agent.py  # 执行Agent
│   │   └── orchestrator_agent.py  # 编排Agent
│   ├── tools/
│   │   ├── base_tool.py       # 工具基类
│   │   └── code_tools.py      # 代码操作工具
│   ├── ui/
│   │   └── console_output.py  # CLI可视化
│   └── utils/
│       └── config.py          # 配置管理
├── prompts/                   # 提示词模板
├── examples/
│   └── demo_run.py           # 演示脚本
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API

编辑 `config/settings.yaml`，填写你的MiniMax API信息：

```yaml
third_party:
  api_key: "your-third-party-api-key"
  base_url: "https://your-third-party-url/v1"
  model_name: "MiniMax-M2.7"

official:
  api_key: "your-official-api-key"
  base_url: "https://api.minimax.chat/v1"
  model_name: "MiniMax-M2.7"
```

### 3. 运行

```bash
# 运行演示
python examples/demo_run.py

# 或使用自定义任务
python src/main.py --task "写一个二分查找算法"

# 指定工作目录
python src/main.py --workspace ./myproject --task "写一个快速排序"
```

## Agent角色

- **Orchestrator**: 任务编排，分析任务并协调其他Agent
- **Coder**: 接收需求，编写代码
- **Executor**: 运行代码，验证正确性
- **Reviewer**: 审查代码质量，发现问题

## 工作流程

```
用户请求
    ↓
Orchestrator分解任务
    ↓
Coder编写代码 → Executor运行 → Reviewer审查
    ↓ (循环直到通过)
任务完成
```

## CLI输出颜色

- 🟡 黄色 (THINK): Agent的推理过程
- 🔵 蓝色 (ACT): 执行的动作
- 🟢 绿色 (OBSERVE): 观察到的结果
- 🔴 红色 (FEEDBACK): 反馈意见
- ⚪ 灰色 (WAITING): 等待状态

## 当前状态

### ✅ 已验证成功

| 项目 | 状态 | 说明 |
|------|------|------|
| 多模型封装 | ✅ | LangChain ChatOpenAI 接口正常工作 |
| ReAct 闭环 | ✅ | Think→Act→Observe→Feedback 正常流转 |
| 代码生成 | ✅ | 成功生成 756 行 Todo REST API |
| 单元测试 | ✅ | 31 个测试全部通过 |
| CLI 可视化 | ✅ | 颜色区分展示执行过程 |

### ⚠️ 已知问题

1. **LLM 调用不稳定** - 有时返回 `choices: null` 或超时
2. **每次迭代重新生成** - 不是增量改进
3. **代码解析依赖格式** - 需要 LLM 输出特定格式

### 📁 生成的文件

- `workspace/todo_api.py` - 756 行，31 测试全通过
- `workspace/demo_app.py` - 参考实现

### 📋 待办事项

完整列表见 [操作指南.md](操作指南.md#待办事项)

**高优先级：**
1. 修复 LLM 调用稳定性问题
2. 实现增量代码改进
3. 改进代码解析器

**中优先级：**
1. 添加 API 速率限制处理
2. 改进 Executor 测试运行
3. 添加执行超时配置

## 文档

- [README.md](README.md) - 项目概述和快速开始
- [操作指南.md](操作指南.md) - 详细操作指南
- [docs/superpowers/specs/](docs/superpowers/specs/) - 设计规格文档
- [docs/superpowers/plans/](docs/superpowers/plans/) - 实现计划文档
