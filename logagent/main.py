#!/usr/bin/env python3
"""
LogAnyAgent - 日志分析AI Agent
命令行入口文件
"""

import argparse
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import Settings, LLMConfig, LogAnalysisConfig, LLMProvider
from schedulers.task_manager import TaskManager
from schedulers.executor import TaskExecutor
from reporters.markdown_reporter import MarkdownReporter
from utils.logger import setup_logger
from core.exceptions import LogAnyAgentError


def create_sample_config() -> str:
    """
    生成示例配置文件内容。

    Returns:
        配置文件内容字符串
    """
    return """# LogAnyAgent 配置文件

[llm]
# LLM提供商: openai, zhipu, local
provider = "openai"

# 模型名称
# OpenAI: gpt-4, gpt-3.5-turbo, etc.
# Zhipu: glm-4, glm-3-turbo, etc.
# Local: llama2, mistral, etc. (via Ollama)
model_name = "gpt-3.5-turbo"

# API密钥 (也可通过环境变量 OPENAI_API_KEY 或 ZHIPUAI_API_KEY 设置)
api_key = "your-api-key-here"

# API基础URL (可选，用于自定义端点)
base_url = null

# 采样温度 (0.0 - 1.0)
temperature = 0.7

# 最大生成token数
max_tokens = 4000

[log_analysis]
# 最大处理日志行数
max_log_lines = 1000000

# 错误关键词列表
error_keywords = ["ERROR", "FATAL", "EXCEPTION", "CRITICAL", "FAILED", "FAILURE"]

# 错误上下文行数
context_lines = 10

# 是否启用敏感信息脱敏
enable_masking = true

# 脱敏模式列表
mask_patterns = ["email", "ip", "phone", "password", "token"]

# 源代码根目录列表（用于读取代码上下文）
source_roots = []

# 配置文件目录列表（用于读取环境配置）
config_dirs = ["./config"]

[workspace]
# 工作目录
workspace_dir = "./workspace"

# 输出目录
output_dir = "./output"

# 日志级别
log_level = "INFO"
"""


def analyze_command(args) -> int:
    """
    执行分析命令。

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    # 加载配置
    if args.config:
        try:
            settings = Settings.from_file(args.config)
        except Exception as e:
            print(f"错误: 无法加载配置文件: {e}", file=sys.stderr)
            return 1
    else:
        # 使用命令行参数创建配置
        provider = LLMProvider(args.provider) if args.provider else LLMProvider.OPENAI
        settings = Settings(
            llm=LLMConfig(
                provider=provider,
                model_name=args.model or "gpt-3.5-turbo",
                api_key=args.api_key,
                temperature=args.temperature if args.temperature is not None else 0.7,
                max_tokens=args.max_tokens if args.max_tokens is not None else 4000,
            ),
            log_analysis=LogAnalysisConfig(),
        )

    try:
        settings.validate()
    except Exception as e:
        print(f"错误: 配置验证失败: {e}", file=sys.stderr)
        return 1

    # 设置日志
    logger = setup_logger(level=settings.log_level)

    # 验证日志文件
    if not Path(args.log_file).exists():
        print(f"错误: 日志文件不存在: {args.log_file}", file=sys.stderr)
        return 1

    logger.info("开始分析日志...")
    logger.info(f"日志文件: {args.log_file}")
    logger.info(f"LLM提供商: {settings.llm.provider.value}")
    logger.info(f"模型: {settings.llm.model_name}")

    # 创建任务管理器和执行器
    task_manager = TaskManager()
    executor = TaskExecutor(task_manager, settings)

    # 创建任务
    task = task_manager.create_task(
        log_source=args.log_file,
        config={"output_format": "markdown"},
    )

    logger.info(f"任务创建成功: {task.task_id}")

    # 执行任务（同步）
    try:
        executor.execute_task_sync(task)
    except LogAnyAgentError as e:
        logger.error(f"分析失败: {e}")
        return 1
    except Exception as e:
        logger.error(f"未预期的错误: {e}")
        return 1

    # 检查结果
    if task.status.value != "completed":
        logger.error(f"任务失败: {task.error_message}")
        return 1

    # 生成报告
    if task.result:
        reporter = MarkdownReporter()
        output_path = args.output or str(Path(settings.output_dir) / f"{task.task_id}.md")
        reporter.save(task.result, output_path)

        logger.info(f"分析完成，报告已保存到: {output_path}")

        # 打印摘要
        print(f"\n{'='*60}")
        print(f"分析结果摘要")
        print(f"{'='*60}")
        print(f"  任务ID:    {task.task_id}")
        print(f"  总行数:    {task.result.total_lines:,}")
        print(f"  错误数:    {task.result.error_count}")
        print(f"  报告文件:  {output_path}")
        print(f"{'='*60}")

        # 打印错误类型分布
        error_types = task.result.get_error_types_summary()
        if error_types:
            print(f"\n错误类型分布:")
            for error_type, count in sorted(error_types.items(), key=lambda x: x[1], reverse=True):
                print(f"  - {error_type}: {count}")

        return 0
    else:
        logger.error("任务失败: 无结果")
        return 1


def status_command(args) -> int:
    """
    执行状态查询命令。

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    # 简化实现：显示版本信息
    print("LogAnyAgent v1.0.0 - 日志分析AI Agent")
    print("\n使用 'logagent --help' 查看帮助信息")
    return 0


def config_sample_command(args) -> int:
    """
    生成示例配置文件。

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    print(create_sample_config())
    return 0


def main() -> int:
    """
    主函数。

    Returns:
        退出码
    """
    parser = argparse.ArgumentParser(
        prog="logagent",
        description="LogAnyAgent - 智能日志分析Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 分析日志文件
  logagent analyze /path/to/test.log

  # 指定输出文件
  logagent analyze /path/to/test.log -o report.md

  # 使用配置文件
  logagent analyze /path/to/test.log -c config.toml

  # 指定LLM提供商
  logagent analyze /path/to/test.log --provider zhipu --model glm-4

  # 生成示例配置
  logagent config-sample > config.toml
        """,
    )

    parser.add_argument(
        "--version", action="version", version="LogAnyAgent v1.0.0"
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # 分析命令
    analyze_parser = subparsers.add_parser(
        "analyze", help="分析日志文件", description="分析日志文件并生成报告"
    )
    analyze_parser.add_argument("log_file", help="日志文件路径")
    analyze_parser.add_argument("-c", "--config", help="配置文件路径")
    analyze_parser.add_argument("-o", "--output", help="输出文件路径")
    analyze_parser.add_argument(
        "-p",
        "--provider",
        choices=["openai", "zhipu", "local"],
        default="openai",
        help="LLM提供商",
    )
    analyze_parser.add_argument("-m", "--model", help="模型名称")
    analyze_parser.add_argument("-k", "--api-key", help="API密钥")
    analyze_parser.add_argument(
        "--temperature", type=float, help="采样温度 (0.0 - 1.0)"
    )
    analyze_parser.add_argument("--max-tokens", type=int, help="最大生成token数")
    analyze_parser.set_defaults(func=analyze_command)

    # 配置示例命令
    config_parser = subparsers.add_parser(
        "config-sample", help="生成示例配置文件", description="生成示例配置文件"
    )
    config_parser.set_defaults(func=config_sample_command)

    # 状态命令
    status_parser = subparsers.add_parser(
        "status", help="查看状态信息", description="查看系统状态信息"
    )
    status_parser.set_defaults(func=status_command)

    # 解析参数
    args = parser.parse_args()

    # 如果没有指定命令，显示帮助
    if not args.command:
        parser.print_help()
        return 1

    # 执行命令
    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\n操作已取消", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
