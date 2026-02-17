"""Configuration management for Claude Proxy."""

import os
import json
from pathlib import Path
from typing import Optional


class Config:
    """Manages configuration for Claude Proxy."""

    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path.home() / ".claude-proxy"
        self.logs_dir = self.config_dir / "logs"
        self.config_file = self.config_dir / "config.json"

        self._ensure_directories()
        self._load_config()

    def _ensure_directories(self):
        """Create necessary directories if they don't exist."""
        self.config_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)

    def _load_config(self):
        """Load configuration from file."""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                self.settings = json.load(f)
        else:
            self.settings = {
                "default_proxy_port": 8888,
                "log_requests": True,
                "log_responses": True,
                "log_headers": True,
                "log_body": True,
                "pretty_print_json": True,
                "max_body_length": 10000,  # chars
                "save_to_file": True,
                "enable_web_ui": True
            }
            self._save_config()

    def _save_config(self):
        """Save configuration to file."""
        with open(self.config_file, 'w') as f:
            json.dump(self.settings, indent=2, fp=f)

    def get(self, key: str, default=None):
        """Get configuration value."""
        return self.settings.get(key, default)

    def set(self, key: str, value):
        """Set configuration value."""
        self.settings[key] = value
        self._save_config()

    def get_log_file(self, session_name: str) -> Path:
        """Get log file path for a session."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return self.logs_dir / f"{session_name}_{timestamp}.log"
