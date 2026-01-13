#!/usr/bin/env python3
"""
LogAnyAgent 基础使用示例

演示如何使用 LogAnyAgent 进行日志分析。
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from logagent.config.settings import Settings, LLMConfig, LogAnalysisConfig, LLMProvider
from logagent.schedulers.task_manager import TaskManager
from logagent.schedulers.executor import TaskExecutor
from logagent.reporters.markdown_reporter import MarkdownReporter
from logagent.utils.logger import setup_logger


def main():
    """主函数"""
    # 设置日志
    logger = setup_logger(level="INFO")

    # 创建配置
    settings = Settings(
        llm=LLMConfig(
            provider=LLMProvider.ZHIPU,
            model_name="glm-4.7",
            api_key="e1533e94c7394847a795fa88b26496b0.wNv8XHlakW4GoRSb",  # 请替换为实际的 API Key
        ),
        log_analysis=LogAnalysisConfig(
            max_log_lines=1_000_000,
            error_keywords=["ERROR", "FATAL", "EXCEPTION", "CRITICAL", "FAILED"],
            context_lines=10,
            enable_masking=True,
        ),
        workspace_dir="./workspace",
        output_dir="./output",
        log_level="INFO",
    )

    # 确保输出目录存在
    settings.ensure_directories()

    # 创建任务管理器和执行器
    task_manager = TaskManager()
    executor = TaskExecutor(task_manager, settings)

    # 创建分析任务
    log_file = "examples/sample_logs/test.log"
    logger.info(f"创建分析任务: {log_file}")

    task = task_manager.create_task(
        log_source=log_file,
        config={"output_format": "markdown"},
    )

    logger.info(f"任务ID: {task.task_id}")

    # 执行任务
    logger.info("开始执行任务...")
    try:
        executor.execute_task_sync(task)
    except Exception as e:
        logger.error(f"任务执行失败: {e}")
        return 1

    # 检查结果
    if task.status.value == "completed" and task.result:
        # 生成报告
        reporter = MarkdownReporter()
        output_path = f"./output/{task.task_id}.md"
        reporter.save(task.result, output_path)

        logger.info(f"分析完成！")
        logger.info(f"报告已保存到: {output_path}")
        logger.info(f"总行数: {task.result.total_lines}")
        logger.info(f"错误数: {task.result.error_count}")

        # 打印错误类型分布
        error_types = task.result.get_error_types_summary()
        if error_types:
            logger.info("错误类型分布:")
            for error_type, count in sorted(
                error_types.items(), key=lambda x: x[1], reverse=True
            ):
                logger.info(f"  - {error_type}: {count}")

        return 0
    else:
        logger.error(f"任务失败: {task.error_message}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
