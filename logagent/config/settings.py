"""
Configuration management for LogAnyAgent.

This module defines configuration classes for the entire system.
"""

import os
import toml
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from pathlib import Path
from enum import Enum

from ..core.exceptions import ConfigurationError


class LLMProvider(Enum):
    """
    Enumeration of supported LLM providers.

    Supported providers:
    - OPENAI: OpenAI API (GPT models)
    - ZHIPU: Zhipu AI API (GLM models)
    - LOCAL: Local models via Ollama or similar
    """

    OPENAI = "openai"
    ZHIPU = "zhipu"
    LOCAL = "local"


@dataclass
class LLMConfig:
    """
    Configuration for Language Model providers.

    Attributes:
        provider: The LLM provider to use
        model_name: Name of the model to use
        api_key: API key for the provider (if required)
        base_url: Custom base URL (for custom endpoints)
        temperature: Sampling temperature (0.0 to 1.0)
        max_tokens: Maximum tokens in the response
    """

    provider: LLMProvider
    model_name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 4000

    def validate(self) -> bool:
        """
        Validate the LLM configuration.

        Returns:
            True if valid

        Raises:
            ConfigurationError: If configuration is invalid
        """
        if not self.model_name:
            raise ConfigurationError("model_name is required")

        if self.provider != LLMProvider.LOCAL and not self.api_key:
            # Check environment variable if api_key not set
            env_key = self._get_api_key_env_var()
            self.api_key = os.getenv(env_key)
            if not self.api_key:
                raise ConfigurationError(f"api_key is required for {self.provider.value}")

        if not 0.0 <= self.temperature <= 1.0:
            raise ConfigurationError("temperature must be between 0.0 and 1.0")

        if self.max_tokens <= 0:
            raise ConfigurationError("max_tokens must be positive")

        return True

    def _get_api_key_env_var(self) -> str:
        """Get the environment variable name for the API key."""
        if self.provider == LLMProvider.OPENAI:
            return "OPENAI_API_KEY"
        elif self.provider == LLMProvider.ZHIPU:
            return "ZHIPUAI_API_KEY"
        return ""


@dataclass
class LogAnalysisConfig:
    """
    Configuration for log analysis behavior.

    Attributes:
        max_log_lines: Maximum number of log lines to process
        error_keywords: Keywords that indicate errors
        context_lines: Number of context lines around errors
        enable_masking: Whether to mask sensitive information
        mask_patterns: Patterns to mask (email, ip, phone, etc.)
        source_roots: Directories containing source code
        config_dirs: Directories containing config files
    """

    max_log_lines: int = 1_000_000
    error_keywords: List[str] = field(default_factory=lambda: [
        "ERROR",
        "FATAL",
        "EXCEPTION",
        "CRITICAL",
        "FAILED",
        "FAILURE",
    ])
    context_lines: int = 10
    enable_masking: bool = True
    mask_patterns: List[str] = field(default_factory=lambda: ["email", "ip", "phone", "password"])
    source_roots: List[str] = field(default_factory=list)
    config_dirs: List[str] = field(default_factory=lambda: ["./config"])

    extra: Dict[str, Any] = field(default_factory=dict)

    def validate(self) -> bool:
        """Validate the log analysis configuration."""
        if self.max_log_lines <= 0:
            raise ConfigurationError("max_log_lines must be positive")
        if self.context_lines < 0:
            raise ConfigurationError("context_lines must be non-negative")
        return True


@dataclass
class Settings:
    """
    Global settings for LogAnyAgent.

    Attributes:
        llm: LLM configuration
        log_analysis: Log analysis configuration
        workspace_dir: Directory for workspace files
        output_dir: Directory for output files
        log_level: Logging level
    """

    llm: LLMConfig
    log_analysis: LogAnalysisConfig
    workspace_dir: str = "./workspace"
    output_dir: str = "./output"
    log_level: str = "INFO"

    @classmethod
    def from_file(cls, config_path: str) -> "Settings":
        """
        Load settings from a TOML configuration file.

        Args:
            config_path: Path to the configuration file

        Returns:
            Settings instance

        Raises:
            ConfigurationError: If file cannot be loaded or parsed
        """
        path = Path(config_path)
        if not path.exists():
            raise ConfigurationError(f"Configuration file not found: {config_path}")

        try:
            with open(path, "r", encoding="utf-8") as f:
                config_data = toml.load(f)
        except Exception as e:
            raise ConfigurationError(f"Failed to load configuration: {e}")

        return cls._from_dict(config_data)

    @classmethod
    def _from_dict(cls, data: Dict[str, Any]) -> "Settings":
        """Create Settings from dictionary."""
        llm_data = data.get("llm", {})
        llm_config = LLMConfig(
            provider=LLMProvider(llm_data.get("provider", "openai")),
            model_name=llm_data.get("model_name", "gpt-3.5-turbo"),
            api_key=llm_data.get("api_key"),
            base_url=llm_data.get("base_url"),
            temperature=llm_data.get("temperature", 0.7),
            max_tokens=llm_data.get("max_tokens", 4000),
        )

        analysis_data = data.get("log_analysis", {})
        log_analysis_config = LogAnalysisConfig(
            max_log_lines=analysis_data.get("max_log_lines", 1_000_000),
            error_keywords=analysis_data.get("error_keywords", []),
            context_lines=analysis_data.get("context_lines", 10),
            enable_masking=analysis_data.get("enable_masking", True),
            mask_patterns=analysis_data.get("mask_patterns", []),
            source_roots=analysis_data.get("source_roots", []),
            config_dirs=analysis_data.get("config_dirs", ["./config"]),
        )

        workspace_data = data.get("workspace", {})
        return cls(
            llm=llm_config,
            log_analysis=log_analysis_config,
            workspace_dir=workspace_data.get("workspace_dir", "./workspace"),
            output_dir=workspace_data.get("output_dir", "./output"),
            log_level=workspace_data.get("log_level", "INFO"),
        )

    def validate(self) -> bool:
        """
        Validate all settings.

        Returns:
            True if all settings are valid
        """
        self.llm.validate()
        self.log_analysis.validate()
        return True

    def ensure_directories(self) -> None:
        """Ensure all required directories exist."""
        Path(self.workspace_dir).mkdir(parents=True, exist_ok=True)
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
