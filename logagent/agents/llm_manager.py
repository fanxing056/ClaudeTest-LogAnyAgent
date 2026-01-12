"""
LLM manager for managing language model instances.

This module provides functionality to create and manage LLM instances
from different providers.
"""

from typing import Optional, Any
from langchain_core.language_models.llms import BaseLLM

from ..config.settings import LLMConfig, LLMProvider
from ..core.exceptions import LLMError


class LLMManager:
    """
    Manages LLM instances from different providers.

    Supports:
    - OpenAI (GPT models)
    - Zhipu AI (GLM models)
    - Local models (via Ollama or similar)
    """

    def __init__(self, config: LLMConfig):
        """
        Initialize the LLM manager.

        Args:
            config: LLM configuration
        """
        self.config = config
        self._llm: Optional[BaseLLM] = None

    def get_llm(self) -> BaseLLM:
        """
        Get the LLM instance (creates if needed).

        Returns:
            LLM instance

        Raises:
            LLMError: If LLM creation fails
        """
        if self._llm is None:
            self._llm = self._create_llm()
        return self._llm

    def _create_llm(self) -> BaseLLM:
        """
        Create an LLM instance based on configuration.

        Returns:
            LLM instance

        Raises:
            LLMError: If provider is not supported or creation fails
        """
        provider = self.config.provider

        if provider == LLMProvider.OPENAI:
            return self._create_openai_llm()
        elif provider == LLMProvider.ZHIPU:
            return self._create_zhipu_llm()
        elif provider == LLMProvider.LOCAL:
            return self._create_local_llm()
        else:
            raise LLMError(f"Unsupported LLM provider: {provider}")

    def _create_openai_llm(self) -> BaseLLM:
        """Create an OpenAI LLM instance."""
        try:
            from langchain_openai import ChatOpenAI
        except ImportError:
            raise LLMError("langchain-openai not installed. Install with: pip install langchain-openai")

        return ChatOpenAI(
            model=self.config.model_name,
            api_key=self.config.api_key,
            base_url=self.config.base_url,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )

    def _create_zhipu_llm(self) -> BaseLLM:
        """Create a Zhipu AI LLM instance."""
        try:
            from langchain_community.chat_models import ChatZhipuAI
        except ImportError:
            raise LLMError("langchain-community not installed. Install with: pip install langchain-community")

        return ChatZhipuAI(
            model=self.config.model_name,
            zhipuai_api_key=self.config.api_key,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )

    def _create_local_llm(self) -> BaseLLM:
        """Create a local LLM instance (via Ollama)."""
        try:
            from langchain_community.llms import Ollama
        except ImportError:
            raise LLMError("langchain-community not installed. Install with: pip install langchain-community")

        return Ollama(
            model=self.config.model_name,
            temperature=self.config.temperature,
        )

    def reset(self) -> None:
        """Reset the LLM instance (forces recreation on next get)."""
        self._llm = None
