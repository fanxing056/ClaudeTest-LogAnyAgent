# LogAnyAgent

> AI-powered log analysis agent for automated testing

LogAnyAgent 是一个基于大模型的智能日志分析 Agent，用于自动化分析大批量测试日志，结合测试框架源代码和环境信息进行协同分析，输出包含错误原因和解决方案的结构化报告。

## 功能特性

### 核心功能

- **日志采集**: 支持从本地文件系统采集日志，支持多种日志格式（文本、JSON）
- **日志预处理**: 日志格式标准化、分段、敏感信息脱敏
- **错误检测**: 自动识别错误信息、提取错误堆栈、关联上下文
- **AI 分析**: 基于大模型的日志语义理解，结合源代码进行协同分析
- **报告生成**: 生成结构化的 Markdown 格式分析报告
- **任务调度**: 支持批量日志分析任务管理

### 支持的 LLM

- OpenAI (GPT-4, GPT-3.5-turbo)
- 智谱AI (GLM-4, GLM-3-turbo)
- 本地模型 (通过 Ollama)

## 安装

### 环境要求

- Python 3.9+
- pip

### 安装步骤

```bash
# 克隆项目
git clone https://github.com/yourusername/LogAnyAgent.git
cd LogAnyAgent

# 安装依赖 (LangChain 1.2.3)
pip install -r requirements.txt

# 或使用 pip install -e . 进行开发安装
pip install -e .
```

## 使用方法

### 命令行使用

```bash
# 分析日志文件
logagent analyze /path/to/test.log

# 指定输出文件
logagent analyze /path/to/test.log -o report.md

# 使用配置文件
logagent analyze /path/to/test.log -c config.toml

# 指定 LLM 提供商和模型
logagent analyze /path/to/test.log --provider zhipu --model glm-4

# 生成示例配置
logagent config-sample > config.toml
```

### 配置文件

创建 `config.toml` 文件：

```toml
[llm]
provider = "openai"
model_name = "gpt-3.5-turbo"
api_key = "your-api-key"
temperature = 0.7
max_tokens = 4000

[log_analysis]
max_log_lines = 1000000
error_keywords = ["ERROR", "FATAL", "EXCEPTION"]
context_lines = 10
enable_masking = true

[workspace]
workspace_dir = "./workspace"
output_dir = "./output"
log_level = "INFO"
```

### Python API 使用

```python
from config.settings import Settings, LLMConfig, LLMProvider
from schedulers.task_manager import TaskManager
from schedulers.executor import TaskExecutor

# 创建配置
settings = Settings(
    llm=LLMConfig(
        provider=LLMProvider.OPENAI,
        model_name="gpt-3.5-turbo",
        api_key="your-api-key",
    ),
    log_analysis=LogAnalysisConfig(),
)

# 创建任务管理器和执行器
task_manager = TaskManager()
executor = TaskExecutor(task_manager, settings)

# 创建并执行任务
task = task_manager.create_task(log_source="/path/to/test.log")
executor.execute_task_sync(task)

# 获取结果
if task.result:
    print(f"错误数: {task.result.error_count}")
    print(f"摘要: {task.result.summary}")
```

## 项目结构

```
logagent/
├── __init__.py
├── main.py                 # CLI 入口
├── config/                 # 配置管理
│   ├── settings.py
│   └── prompts.py
├── core/                   # 核心基础类
│   ├── base.py
│   └── exceptions.py
├── models/                 # 数据模型
│   ├── log_entry.py
│   ├── error_info.py
│   ├── analysis_result.py
│   └── task.py
├── collectors/             # 日志采集
│   ├── base.py
│   ├── file_collector.py
│   └── parser.py
├── preprocessors/          # 日志预处理
│   ├── base.py
│   ├── normalizer.py
│   ├── segmenter.py
│   └── masker.py
├── detectors/              # 错误检测
│   ├── error_detector.py
│   ├── stack_extractor.py
│   └── context_builder.py
├── tools/                  # 知识库工具
│   ├── base.py
│   ├── code_reader.py
│   ├── config_reader.py
│   └── langchain_tools.py
├── agents/                 # AI 分析引擎
│   ├── base.py
│   ├── llm_manager.py
│   └── log_analyzer.py
├── reporters/              # 报告生成
│   ├── base.py
│   ├── markdown_reporter.py
│   └── templates/
├── schedulers/             # 任务调度
│   ├── task_queue.py
│   ├── task_manager.py
│   └── executor.py
└── utils/                  # 工具函数
    ├── file_utils.py
    ├── logger.py
    └── validators.py
```

## 示例

### 示例日志

```
2024-01-15 10:30:00 ERROR [database] Failed to execute query
2024-01-15 10:30:01 ERROR [database] Error: Duplicate entry for key
2024-01-15 10:30:02 ERROR [api] Failed to create user
```

### 分析报告示例

```markdown
# 日志分析报告

**生成时间**: 2024-01-15 10:35:00
**任务ID**: abc123
**日志文件**: test.log
**总行数**: 150
**错误数**: 3

## 分析摘要

检测到数据库相关错误，主要是由于重复键冲突导致用户创建失败。

## 错误详情

### 错误 1: DatabaseError
**错误消息**: Failed to execute query
**模块**: database
**根本原因**: 违反数据库唯一约束
**解决方案**: 在插入前检查是否已存在相同记录
```

## 开发

### 运行测试

```bash
# 运行所有测试
python -m pytest tests/

# 运行特定测试
python tests/test_log_entry.py
python tests/test_error_detector.py
```

### 代码格式化

```bash
# 使用 Black 格式化
black logagent/

# 使用 isort 排序导入
isort logagent/
```

## 版本历史

### v1.0.0 (MVP)

- 实现所有核心模块
- 支持基本的日志上传和分析
- 输出 Markdown 格式报告
- 支持多种 LLM 提供商

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License
