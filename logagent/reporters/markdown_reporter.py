"""
Markdown report generator.

This module provides functionality to generate Markdown format reports.
"""

from typing import Optional
from datetime import datetime
from pathlib import Path

from ..models.analysis_result import AnalysisResult
from ..models.error_info import ErrorInfo
from .base import BaseReporter


class MarkdownReporter(BaseReporter):
    """
    Generates Markdown format analysis reports.

    Produces structured reports with:
    - Analysis summary
    - Error details
    - Statistics
    - Recommendations
    """

    def __init__(self, config: dict = None):
        """
        Initialize the reporter.

        Args:
            config: Configuration dictionary with keys:
                - template_dir: Directory containing report templates
                - include_context: Whether to include error context
                - max_errors: Maximum number of errors to detail
        """
        super().__init__(config or {})
        self.template_dir = config.get("template_dir", None) if config else None
        self.include_context = config.get("include_context", True) if config else True
        self.max_errors = config.get("max_errors", 50) if config else 50

    def validate(self) -> bool:
        """Validate the reporter configuration."""
        return True

    def generate(self, result: AnalysisResult) -> str:
        """
        Generate a Markdown report.

        Args:
            result: AnalysisResult to generate report from

        Returns:
            Markdown formatted report as a string
        """
        sections = []

        # Header
        sections.append(self._generate_header(result))

        # Summary
        sections.append(self._generate_summary(result))

        # Error details
        sections.append(self._generate_error_details(result))

        # Statistics
        sections.append(self._generate_statistics(result))

        # Footer
        sections.append(self._generate_footer(result))

        return "\n\n".join(sections)

    def save(self, result: AnalysisResult, output_path: str) -> None:
        """
        Save the report to a file.

        Args:
            result: AnalysisResult to generate report from
            output_path: Path to save the report
        """
        content = self.generate(result)
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)

    def _generate_header(self, result: AnalysisResult) -> str:
        """Generate the report header."""
        lines = [
            "# 日志分析报告",
            "",
            f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**任务ID**: `{result.task_id}`",
            f"**日志文件**: `{result.log_file_path}`",
            f"**总行数**: {result.total_lines:,}",
            f"**错误数**: {result.error_count}",
        ]
        return "\n".join(lines)

    def _generate_summary(self, result: AnalysisResult) -> str:
        """Generate the analysis summary section."""
        lines = [
            "## 分析摘要",
            "",
            result.summary or "无摘要信息。",
        ]
        return "\n".join(lines)

    def _generate_error_details(self, result: AnalysisResult) -> str:
        """Generate the error details section."""
        lines = ["## 错误详情", ""]

        if not result.errors:
            lines.append("✅ 未检测到错误。")
            return "\n".join(lines)

        # Limit number of errors detailed
        errors_to_show = result.errors[:self.max_errors]

        for idx, error in enumerate(errors_to_show, 1):
            lines.append(f"### 错误 {idx}: {error.error_type}")
            lines.append("")
            lines.append(f"**错误消息**: {error.error_message}")

            if error.module:
                lines.append(f"**模块**: `{error.module}`")

            if error.occurrence_time:
                lines.append(f"**发生时间**: {error.occurrence_time.strftime('%Y-%m-%d %H:%M:%S')}")

            if error.root_cause:
                lines.append(f"**根本原因**: {error.root_cause}")

            if error.solution:
                lines.append(f"**解决方案**: {error.solution}")

            # Context
            if self.include_context and (error.context_before or error.context_after):
                lines.append("")
                lines.append("**上下文**:")
                lines.append("")
                lines.append("```")

                if error.context_before:
                    if len(error.context_before) > 3:
                        lines.append("... 前几行 ...")
                    lines.extend(error.context_before[-3:])

                if error.context_after:
                    lines.extend(error.context_after[:3])
                    if len(error.context_after) > 3:
                        lines.append("... 后几行 ...")

                lines.append("```")

            lines.append("")

        if len(result.errors) > self.max_errors:
            lines.append(f"*... 还有 {len(result.errors) - self.max_errors} 个错误未详细列出*")

        return "\n".join(lines)

    def _generate_statistics(self, result: AnalysisResult) -> str:
        """Generate the statistics section."""
        lines = ["## 统计信息", ""]

        # Error type distribution
        error_types = result.get_error_types_summary()
        if error_types:
            lines.append("### 错误类型分布")
            lines.append("")
            lines.append("| 错误类型 | 数量 | 占比 |")
            lines.append("|---------|------|------|")

            total = sum(error_types.values())
            for error_type, count in sorted(error_types.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total * 100) if total > 0 else 0
                lines.append(f"| {error_type} | {count} | {percentage:.1f}% |")

            lines.append("")

        # Module distribution
        module_errors = result.get_errors_by_module()
        if module_errors:
            lines.append("### 按模块分布")
            lines.append("")
            lines.append("| 模块 | 错误数 |")
            lines.append("|------|--------|")

            for module, errors in sorted(module_errors.items(), key=lambda x: len(x[1]), reverse=True):
                lines.append(f"| `{module}` | {len(errors)} |")

            lines.append("")

        # Unresolved errors
        unresolved = result.get_unresolved_errors()
        lines.append(f"### 其他统计")
        lines.append("")
        lines.append(f"- 未解决错误: **{len(unresolved)}**")
        lines.append(f"- 已解决错误: **{result.error_count - len(unresolved)}**")
        lines.append("")

        return "\n".join(lines)

    def _generate_footer(self, result: AnalysisResult) -> str:
        """Generate the report footer."""
        lines = [
            "---",
            "",
            "*本报告由 LogAnyAgent 自动生成*",
            f"*分析时间: {result.analysis_time.strftime('%Y-%m-%d %H:%M:%S') if result.analysis_time else 'N/A'}*",
        ]
        return "\n".join(lines)
