"""
LLM manager for managing language model instances.

This module provides functionality to create and manage LLM instances
using LangChain 1.2.3 APIs (requires Python 3.10+).
"""

from typing import Optional
from langchain_core.language_models.chat_models import BaseChatModel

from ..config.settings import LLMConfig, LLMProvider
from ..core.exceptions import LLMError


class LLMManager:
    """
    Manages LLM instances from different providers.

    Supports:
    - OpenAI (GPT models)
    - Anthropic (Claude models)
    - Zhipu AI (GLM models)
    - Local models (via Ollama)

    Uses LangChain 1.2.3 init_chat_model for unified model initialization.
    """

    def __init__(self, config: LLMConfig):
        """
        Initialize the LLM manager.

        Args:
            config: LLM configuration
        """
        self.config = config
        self._llm: Optional[BaseChatModel] = None

    def get_llm(self) -> BaseChatModel:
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

    def _create_llm(self) -> BaseChatModel:
        """
        Create an LLM instance using LangChain's init_chat_model.

        LangChain 1.2.3 provides init_chat_model as a unified way to
        initialize chat models from different providers.

        Returns:
            LLM instance

        Raises:
            LLMError: If provider is not supported or creation fails
        """
        try:
            from langchain.chat_models import init_chat_model
        except ImportError:
            raise LLMError("LangChain 1.2.3 not installed. Install with: pip install 'langchain==1.2.3'")

        # Build model config
        model_config = {
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }

        # Add API key if provided
        if self.config.api_key:
            model_config["api_key"] = self.config.api_key

        # Add custom base URL if provided
        if self.config.base_url:
            model_config["base_url"] = self.config.base_url

        # Build model identifier with provider prefix
        model_id = self._get_model_id()

        try:
            llm = init_chat_model(
                model=model_id,
                **model_config,
            )
            return llm
        except Exception as e:
            # Fallback to direct creation if init_chat_model fails
            return self._create_llm_fallback()

    def _get_model_id(self) -> str:
        """
        Get the model identifier for LangChain.

        In LangChain 1.2.3, use the format "provider:model_name" for explicit provider specification.

        Returns:
            Model identifier string
        """
        provider = self.config.provider

        # Provider prefixes for LangChain 1.2.3
        provider_prefixes = {
            LLMProvider.OPENAI: "openai",
            LLMProvider.ZHIPU: None,  # Zhipu not supported by init_chat_model, will use fallback
            LLMProvider.LOCAL: "ollama",
        }

        prefix = provider_prefixes.get(provider)

        if prefix:
            return f"{prefix}:{self.config.model_name}"

        return self.config.model_name

    def _create_llm_fallback(self) -> BaseChatModel:
        """
        Fallback method to create LLM instance directly.

        Used when init_chat_model doesn't support a particular provider (e.g., Zhipu).

        Returns:
            LLM instance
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

    def _create_openai_llm(self) -> BaseChatModel:
        """Create an OpenAI LLM instance directly."""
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

    def _create_zhipu_llm(self) -> BaseChatModel:
        """Create a Zhipu AI LLM instance directly."""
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

    def _create_local_llm(self) -> BaseChatModel:
        """Create a local LLM instance (via Ollama) directly."""
        try:
            from langchain_ollama import ChatOllama
        except ImportError:
            raise LLMError("langchain-ollama not installed. Install with: pip install langchain-ollama")

        return ChatOllama(
            model=self.config.model_name,
            temperature=self.config.temperature,
        )

    def reset(self) -> None:
        """Reset the LLM instance (forces recreation on next get)."""
        self._llm = None
