"""
LLM prompt templates for LogAnyAgent.

This module contains prompt templates used by the AI analysis engine.
"""


class PromptTemplates:
    """
    Collection of prompt templates for LLM interactions.

    These templates are used by the LangChain agent to guide
    the log analysis process.
    """

    # System prompt for the log analysis agent
    SYSTEM_PROMPT = """你是一个专业的测试日志分析专家。你的任务是分析测试日志，识别错误，并结合源代码和配置信息找出根本原因。

**能力：**
1. 分析日志中的错误信息
2. 使用工具读取相关源代码
3. 使用工具查看环境配置
4. 分析错误根本原因
5. 提供解决方案建议

**分析原则：**
- 始终使用可用的工具来获取更多信息
- 优先查看错误发生处的源代码
- 关注错误上下文（前后几行日志）
- 提供可操作的解决方案
- 用清晰简洁的语言描述问题

请始终使用可用的工具来获取更多信息，以提供准确的分析结果。
"""

    # Template for analyzing a single error
    ERROR_ANALYSIS = """请分析以下错误：

**错误类型**: {error_type}
**错误消息**: {error_message}
**发生位置**: {module}

**错误上下文**:
前几行日志:
{context_before}

后几行日志:
{context_after}

请使用工具读取相关源代码和配置信息，然后提供：
1. **错误类型分类**
2. **根本原因分析**
3. **解决方案建议**

如果有可用的工具，请使用它们来获取更多上下文信息。
"""

    # Template for full log analysis
    LOG_ANALYSIS = """请分析以下测试日志：

**基本信息**:
- 总日志行数: {total_lines}
- 错误数量: {error_count}
- 日志文件: {log_file}

**错误摘要**:
{error_summary}

**错误详情**:
{error_details}

请使用工具读取相关源代码和配置信息以获取更多上下文，然后提供：

1. **整体分析摘要**: 对整个日志的总体评估
2. **主要问题类型**: 列出主要的问题类别
3. **根本原因分析**: 分析问题产生的根本原因
4. **解决方案建议**: 针对每个主要问题提供解决方案

请确保分析深入、准确，并提供可操作的解决方案。
"""

    # Template for code analysis request
    CODE_ANALYSIS = """请分析以下代码片段，并解释可能导致错误的原因：

**文件**: {file_path}
**行号**: {line_number}

**代码**:
```python
{code}
```

**相关错误**:
{error_message}

请分析这段代码中可能存在的问题，并建议如何修复。
"""

    # Template for configuration analysis
    CONFIG_ANALYSIS = """请分析以下配置，并检查是否存在问题：

**配置文件**: {config_name}

**配置内容**:
```
{config_content}
```

**相关错误**: {error_message}

请检查配置中可能存在的问题（如值错误、缺失配置、格式错误等）。
"""

    # Template for multi-round conversation
    FOLLOW_UP_QUESTION = """基于之前的分析，我有以下后续问题：

{question}

**之前的分析结果**:
{previous_analysis}

请基于这些信息提供更详细的解答。
"""

    # Template for summary generation
    SUMMARY_GENERATION = """请基于以下分析结果生成简洁的摘要：

**分析结果**:
{analysis_result}

**检测到的错误**:
{errors}

请生成一个包含以下内容的摘要：
1. 问题概述
2. 关键发现
3. 主要建议

摘要应该简洁明了，适合快速阅读。
"""

    @staticmethod
    def format_context_before(lines: list, max_lines: int = 5) -> str:
        """Format context lines before the error."""
        if not lines:
            return "(无上下文)"
        if len(lines) <= max_lines:
            return "\n".join(lines)
        return "...\n" + "\n".join(lines[-max_lines:])

    @staticmethod
    def format_context_after(lines: list, max_lines: int = 5) -> str:
        """Format context lines after the error."""
        if not lines:
            return "(无上下文)"
        if len(lines) <= max_lines:
            return "\n".join(lines)
        return "\n".join(lines[:max_lines]) + "\n..."

    @staticmethod
    def format_error_summary(errors: list) -> str:
        """Format a list of errors into a summary."""
        if not errors:
            return "未检测到错误"

        lines = []
        for i, error in enumerate(errors[:10], 1):
            lines.append(f"{i}. {error.error_type}: {error.error_message[:100]}...")

        if len(errors) > 10:
            lines.append(f"... 还有 {len(errors) - 10} 个错误")

        return "\n".join(lines)

    @staticmethod
    def format_error_details(errors: list) -> str:
        """Format detailed error information."""
        if not errors:
            return "无"

        lines = []
        for i, error in enumerate(errors[:20], 1):
            lines.append(f"\n### 错误 {i}: {error.error_type}")
            lines.append(f"**消息**: {error.error_message}")
            if error.module:
                lines.append(f"**模块**: {error.module}")
            if error.root_cause:
                lines.append(f"**原因**: {error.root_cause}")
            if error.solution:
                lines.append(f"**解决方案**: {error.solution}")

        return "\n".join(lines)
