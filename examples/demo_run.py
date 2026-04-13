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
from src.tools import get_all_tools
from src.ui.console_output import console

def main():
    console.section("🚀 Multi-Agent ReAct Todo REST API 开发演示")

    # 1. 初始化模型工厂（LangChain封装）
    from src.utils.config import Config
    config = Config("config/settings.yaml")

    factory = LLMFactory(config.third_party, config.official)

    # 2. 获取工具
    tools = get_all_tools()

    # 3. 创建Agent团队
    coder = CoderAgent(
        name="Coder",
        llm=factory.get_llm("third_party"),
        tools=tools,
        workspace="./workspace"
    )

    executor = ExecutorAgent(
        name="Executor",
        llm=factory.get_llm("third_party"),
        tools=tools,
        workspace="./workspace"
    )

    reviewer = ReviewerAgent(
        name="Reviewer",
        llm=factory.get_llm("third_party"),
        tools=tools
    )

    orchestrator = OrchestratorAgent(
        name="Orchestrator",
        llm=factory.get_llm("third_party"),
        max_iterations=3
    )
    orchestrator.set_agents(coder, reviewer, executor)

    # 4. 定义任务
    task = "开发一个Todo REST API，支持创建、查询、更新、删除待办事项"

    # 5. 运行开发流程
    console.info(f"📋 任务：{task}")
    result = orchestrator.run(task)

    # 6. 输出结果
    console.section("📊 执行结果")
    print(f"迭代次数: {result['iterations']}")
    print(f"任务状态: {'✅ 成功' if result['success'] else '❌ 失败'}")

if __name__ == "__main__":
    main()