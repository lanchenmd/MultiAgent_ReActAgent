"""主程序入口"""
import os
import sys
import argparse
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.llm_factory import LLMFactory
from src.agents import CoderAgent, ReviewerAgent, ExecutorAgent, OrchestratorAgent
from src.tools.code_tools import get_all_tools
from src.utils.config import Config
from src.ui.console_output import console


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Multi-Agent ReAct 代码开发系统")
    parser.add_argument(
        "--task",
        type=str,
        default="帮我写一个快速排序算法，并添加单元测试",
        help="要完成的任务描述"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="./config/settings.yaml",
        help="配置文件路径"
    )
    parser.add_argument(
        "--workspace",
        type=str,
        default="./workspace",
        help="工作目录"
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=5,
        help="最大迭代次数"
    )
    return parser.parse_args()


def main():
    """主函数"""
    args = parse_args()

    console.section("🤖 Multi-Agent ReAct 代码开发系统")

    # 加载配置
    try:
        config = Config(args.config)
        console.info(f"配置加载成功: {args.config}")
    except Exception as e:
        console.error(f"配置加载失败: {e}")
        console.info("请检查配置文件是否存在且格式正确")
        sys.exit(1)

    # 检查API配置
    if not config.third_party.get("api_key") or config.third_party.get("api_key") == "YOUR_THIRD_PARTY_API_KEY":
        console.error("第三方API配置未填写")
        console.info("请编辑 config/settings.yaml 填写你的API信息")
        sys.exit(1)

    # 创建工作目录
    os.makedirs(args.workspace, exist_ok=True)

    # 创建LLM工厂
    console.info("初始化LLM模型...")
    try:
        llm_factory = LLMFactory(
            third_party_config=config.third_party,
            official_config=config.official,
        )
        console.success("LLM模型初始化成功")
    except Exception as e:
        console.error(f"LLM初始化失败: {e}")
        sys.exit(1)

    # 获取工具
    tools = get_all_tools()
    console.info(f"已加载 {len(tools)} 个工具")

    # 创建子Agent (官方API余额不足，暂时使用第三方API)
    console.info("创建Agent团队...")

    # 由于官方API余额不足，所有Agent暂时使用第三方API
    # 如果官方API可用，可以分别使用不同的API实现多模型协作演示
    available_llm = llm_factory.third_party  # 暂时只用第三方API

    coder = CoderAgent(
        name="Coder",
        llm=available_llm,
        tools=tools,
        workspace=args.workspace,
    )

    reviewer = ReviewerAgent(
        name="Reviewer",
        llm=available_llm,
        tools=tools,
    )

    executor = ExecutorAgent(
        name="Executor",
        llm=available_llm,
        tools=tools,
        workspace=args.workspace,
    )

    # 创建编排Agent
    orchestrator = OrchestratorAgent(
        name="Orchestrator",
        llm=available_llm,
        max_iterations=args.max_iterations,
    )
    orchestrator.set_agents(coder, reviewer, executor)

    console.success("Agent团队创建成功")

    # 运行任务
    console.section(f"📋 任务: {args.task}")

    result = orchestrator.run(args.task)

    # 输出结果
    console.section("📊 执行结果")
    console.info(f"迭代次数: {result['iterations']}")
    console.info(f"成功: {'是' if result['success'] else '否'}")

    if result.get("final_code"):
        console.info(f"生成文件: {result['final_code']}")

    # 保存执行轨迹
    trace_file = os.path.join(args.workspace, "execution_trace.txt")
    with open(trace_file, "w", encoding="utf-8") as f:
        f.write(f"任务: {args.task}\n")
        f.write(f"迭代次数: {result['iterations']}\n")
        f.write(f"成功: {result['success']}\n")
        f.write(f"生成文件: {result.get('final_code', 'N/A')}\n")
        f.write("\n详细步骤:\n")
        for step in result.get("steps", []):
            f.write(f"\n--- 步骤 {step['step']} ---\n")
            for action in step.get("actions", []):
                f.write(f"Agent: {action['agent']}\n")
                f.write(f"结果: {action['result']}\n\n")

    console.info(f"执行轨迹已保存到: {trace_file}")

    return 0 if result["success"] else 1


if __name__ == "__main__":
    sys.exit(main())
