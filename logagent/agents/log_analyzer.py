"""
Log analyzer agent for analyzing log entries.

This module provides the main AI agent for log analysis using LangChain 1.2.3 APIs.
"""

import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..config.settings import Settings
from ..models.log_entry import LogEntry
from ..models.error_info import ErrorInfo
from ..models.analysis_result import AnalysisResult
from ..config.prompts import PromptTemplates
from ..core.exceptions import AnalysisError, LLMError
from .base import BaseAgent


class LogAnalyzer(BaseAgent):
    """
    AI-powered log analyzer agent.

    Uses LLM to analyze logs and provide:
    - Error classification
    - Root cause analysis
    - Solution recommendations

    Built with LangChain 1.2.3 create_agent API.
    """

    def __init__(self, settings: Settings):
        """
        Initialize the log analyzer.

        Args:
            settings: Application settings
        """
        # Initialize settings before calling super().__init__() to avoid issues with validate()
        self.settings = settings
        self.llm_manager = None
        self.tools = None
        self.agent = None
        super().__init__(settings.__dict__ if hasattr(settings, "__dict__") else {})

        # Initialize LLM manager
        from .llm_manager import LLMManager
        self.llm_manager = LLMManager(settings.llm)

        # Create tools
        from ..tools.langchain_tools import create_langchain_tools
        tool_config = {
            "source_roots": settings.log_analysis.source_roots,
            "config_dirs": settings.log_analysis.config_dirs,
        }
        self.tools = create_langchain_tools(tool_config)

        # Create agent
        self._setup_agent()

    def validate(self) -> bool:
        """Validate the analyzer configuration."""
        self.settings.validate()
        return True

    def _setup_agent(self) -> None:
        """
        Set up the LangChain agent using create_agent.

        LangChain 1.2.3 provides create_agent as a simpler way to create agents.
        """
        try:
            from langchain.agents import create_agent
        except ImportError:
            raise AnalysisError("LangChain 1.2.3 not installed. Install with: pip install 'langchain==1.2.3'")

        # Get the model
        model = self.llm_manager.get_llm()

        # System prompt for the agent
        system_prompt = PromptTemplates.SYSTEM_PROMPT

        # Create agent with LangChain 1.2.3 API
        self.agent = create_agent(
            model=model,
            tools=self.tools,
            system_prompt=system_prompt,
        )

    def analyze(
        self, log_entries: List[LogEntry], error_infos: List[ErrorInfo]
    ) -> AnalysisResult:
        """
        Analyze log entries and errors.

        Args:
            log_entries: List of all log entries
            error_infos: List of detected errors

        Returns:
            AnalysisResult with findings and recommendations
        """
        task_id = str(uuid.uuid4())

        try:
            # Build analysis prompt
            analysis_prompt = self._build_analysis_prompt(log_entries, error_infos)

            # Run agent analysis using LangChain 1.2.3 invoke
            result = self.agent.invoke({
                "messages": [{"role": "user", "content": analysis_prompt}]
            })

            # Extract the response from the result
            response_content = self._extract_response_content(result)

            # Create analysis result
            analysis_result = AnalysisResult(
                task_id=task_id,
                log_file_path="",
                total_lines=len(log_entries),
                error_count=len(error_infos),
                errors=error_infos,
                summary=response_content,
                analysis_time=datetime.now(),
            )

            # Update error info with AI analysis
            self._update_errors_with_ai_analysis(error_infos, response_content)

            return analysis_result

        except Exception as e:
            raise AnalysisError(f"Analysis failed: {e}")

    def analyze_single_error(
        self, error_info: ErrorInfo, log_entries: List[LogEntry]
    ) -> Dict[str, Any]:
        """
        Analyze a single error in detail.

        Args:
            error_info: The error to analyze
            log_entries: All log entries for context

        Returns:
            Analysis results with root cause and solution
        """
        # Build prompt for single error
        prompt = PromptTemplates.ERROR_ANALYSIS.format(
            error_type=error_info.error_type,
            error_message=error_info.error_message,
            module=error_info.module or "Unknown",
            context_before=PromptTemplates.format_context_before(
                [e.raw for e in error_info.context_before]
            ),
            context_after=PromptTemplates.format_context_after(
                [e.raw for e in error_info.context_after]
            ),
        )

        try:
            result = self.agent.invoke({
                "messages": [{"role": "user", "content": prompt}]
            })
            response = self._extract_response_content(result)
            return {"analysis": response}
        except Exception as e:
            return {"analysis": f"Analysis failed: {e}"}

    def chat(self, message: str, context: Dict[str, Any] = None) -> str:
        """
        Handle a chat message.

        Args:
            message: User message
            context: Optional context information

        Returns:
            Agent response
        """
        try:
            result = self.agent.invoke({
                "messages": [{"role": "user", "content": message}]
            })
            return self._extract_response_content(result)
        except Exception as e:
            return f"Error: {e}"

    def _extract_response_content(self, result: Any) -> str:
        """
        Extract the response content from agent result.

        Args:
            result: Result from agent.invoke()

        Returns:
            Response content as string
        """
        # Handle different response formats from LangChain 1.2.3
        if isinstance(result, dict):
            # Try common keys
            if "messages" in result:
                messages = result["messages"]
                if messages and len(messages) > 0:
                    last_message = messages[-1]
                    if isinstance(last_message, dict) and "content" in last_message:
                        return last_message["content"]
                    elif hasattr(last_message, "content"):
                        return last_message.content

            # Try output key
            if "output" in result:
                return result["output"]

            # Try response key
            if "response" in result:
                return result["response"]

            # Try content key
            if "content" in result:
                return result["content"]

        # If result is a string, return it directly
        if isinstance(result, str):
            return result

        # Fallback: convert to string
        return str(result)

    def _build_analysis_prompt(
        self, log_entries: List[LogEntry], error_infos: List[ErrorInfo]
    ) -> str:
        """Build the analysis prompt."""
        error_summary = PromptTemplates.format_error_summary(error_infos)
        error_details = PromptTemplates.format_error_details(error_infos)

        return PromptTemplates.LOG_ANALYSIS.format(
            total_lines=len(log_entries),
            error_count=len(error_infos),
            log_file="log file",
            error_summary=error_summary,
            error_details=error_details,
        )

    def _update_errors_with_ai_analysis(
        self, error_infos: List[ErrorInfo], analysis_output: str
    ) -> None:
        """Update error info with AI-generated analysis."""
        # Try to extract structured information from the output
        for error in error_infos:
            # Look for error-specific analysis in the output
            if error.error_type in analysis_output:
                # Extract relevant section
                lines = analysis_output.split("\n")
                in_section = False
                section_lines = []

                for line in lines:
                    if error.error_type in line:
                        in_section = True
                    elif in_section and line.strip():
                        section_lines.append(line)
                    elif in_section and not line.strip():
                        break

                if section_lines:
                    section_text = "\n".join(section_lines)
                    # Try to extract root cause and solution
                    if "root cause" in section_text.lower() or "原因" in section_text:
                        error.root_cause = section_text
                    if "solution" in section_text.lower() or "解决方案" in section_text:
                        error.solution = section_text
