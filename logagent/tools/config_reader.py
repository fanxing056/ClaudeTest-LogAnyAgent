"""
Configuration reader tool for reading config files.

This module provides functionality to read configuration files
for error analysis.
"""

import json
from typing import Any, Dict, Optional
from pathlib import Path

from .base import BaseTool


class ConfigReader(BaseTool):
    """
    Tool for reading configuration files.

    Supports:
    - JSON files
    - YAML files
    - TOML files
    - INI files
    - Plain text files
    """

    def __init__(self, config: dict = None):
        """
        Initialize the config reader.

        Args:
            config: Configuration dictionary with keys:
                - config_dirs: List of directories to search for configs
                - encoding: File encoding (default: utf-8)
        """
        self.config_dirs = config.get("config_dirs", ["./config"]) if config else ["./config"]
        self.encoding = config.get("encoding", "utf-8") if config else "utf-8"

    def get_name(self) -> str:
        """Get the tool name."""
        return "config_reader"

    def get_description(self) -> str:
        """Get the tool description."""
        return "Reads configuration files (JSON, YAML, TOML, INI) to understand environment settings and potential misconfigurations."

    def run(self, config_name: str) -> Dict[str, Any]:
        """
        Read a configuration file.

        Args:
            config_name: Name or path of the configuration file

        Returns:
            Configuration data as a dictionary
        """
        file_path = self._find_config(config_name)
        if not file_path:
            return {"error": f"Configuration file not found: {config_name}"}

        return self._read_config(file_path)

    def _find_config(self, config_name: str) -> Optional[Path]:
        """
        Find a configuration file.

        Args:
            config_name: Name or path of the config file

        Returns:
            Path object if found, None otherwise
        """
        # Try as absolute path first
        path = Path(config_name)
        if path.exists() and path.is_file():
            return path

        # Try with common extensions
        extensions = [".json", ".yaml", ".yml", ".toml", ".ini", ".conf", ".cfg"]
        for ext in extensions:
            path = Path(config_name + ext)
            if path.exists() and path.is_file():
                return path

        # Search in config directories
        for config_dir in self.config_dirs:
            dir_path = Path(config_dir)
            if not dir_path.exists():
                continue

            # Try exact name
            path = dir_path / config_name
            if path.exists() and path.is_file():
                return path

            # Try with extensions
            for ext in extensions:
                path = dir_path / f"{config_name}{ext}"
                if path.exists() and path.is_file():
                    return path

        return None

    def _read_config(self, file_path: Path) -> Dict[str, Any]:
        """
        Read a configuration file.

        Args:
            file_path: Path to the config file

        Returns:
            Configuration data as a dictionary
        """
        suffix = file_path.suffix.lower()

        try:
            if suffix == ".json":
                return self._read_json(file_path)
            elif suffix in [".yaml", ".yml"]:
                return self._read_yaml(file_path)
            elif suffix == ".toml":
                return self._read_toml(file_path)
            elif suffix in [".ini", ".conf", ".cfg"]:
                return self._read_ini(file_path)
            else:
                return self._read_text(file_path)

        except Exception as e:
            return {"error": f"Failed to read config file: {e}"}

    def _read_json(self, file_path: Path) -> Dict[str, Any]:
        """Read a JSON configuration file."""
        with open(file_path, "r", encoding=self.encoding) as f:
            return json.load(f)

    def _read_yaml(self, file_path: Path) -> Dict[str, Any]:
        """Read a YAML configuration file."""
        try:
            import yaml
            with open(file_path, "r", encoding=self.encoding) as f:
                return yaml.safe_load(f)
        except ImportError:
            return {"error": "PyYAML not installed. Install with: pip install pyyaml"}

    def _read_toml(self, file_path: Path) -> Dict[str, Any]:
        """Read a TOML configuration file."""
        try:
            import toml
            with open(file_path, "r", encoding=self.encoding) as f:
                return toml.load(f)
        except ImportError:
            return {"error": "toml not installed. Install with: pip install toml"}

    def _read_ini(self, file_path: Path) -> Dict[str, Any]:
        """Read an INI configuration file."""
        import configparser
        parser = configparser.ConfigParser()
        parser.read(file_path, encoding=self.encoding)

        result = {}
        for section in parser.sections():
            result[section] = dict(parser.items(section))
        return result

    def _read_text(self, file_path: Path) -> Dict[str, Any]:
        """Read a plain text configuration file."""
        with open(file_path, "r", encoding=self.encoding) as f:
            content = f.read()
        return {"raw_content": content, "file": str(file_path)}

    def list_configs(self) -> list:
        """
        List all available configuration files.

        Returns:
            List of configuration file paths
        """
        configs = []

        for config_dir in self.config_dirs:
            dir_path = Path(config_dir)
            if not dir_path.exists():
                continue

            extensions = [".json", ".yaml", ".yml", ".toml", ".ini", ".conf", ".cfg"]
            for ext in extensions:
                configs.extend([str(f) for f in dir_path.glob(f"*{ext}")])

        return configs
