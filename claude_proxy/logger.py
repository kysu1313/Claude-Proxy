"""Request/response logging for Claude Proxy."""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
import threading


class ProxyLogger:
    """Logs HTTP requests and responses."""

    def __init__(self, log_file: Optional[Path] = None, config=None):
        self.log_file = log_file
        self.config = config
        self.request_count = 0
        self.lock = threading.Lock()

        if self.log_file:
            # Create/clear the log file
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write(f"=== Claude Proxy Log Started at {datetime.now()} ===\n\n")

    def log_request(self, method: str, url: str, headers: Dict, body: Optional[str] = None):
        """Log an HTTP request."""
        with self.lock:
            self.request_count += 1
            request_id = self.request_count

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

            log_entry = {
                "id": request_id,
                "timestamp": timestamp,
                "type": "REQUEST",
                "method": method,
                "url": url,
                "headers": dict(headers) if self.config.get("log_headers", True) else None,
                "body": self._format_body(body) if self.config.get("log_body", True) and body else None
            }

            self._write_log(log_entry)
            return request_id

    def log_response(self, request_id: int, status_code: int, headers: Dict, body: Optional[str] = None, duration_ms: float = 0):
        """Log an HTTP response."""
        with self.lock:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

            log_entry = {
                "id": request_id,
                "timestamp": timestamp,
                "type": "RESPONSE",
                "status_code": status_code,
                "duration_ms": round(duration_ms, 2),
                "headers": dict(headers) if self.config.get("log_headers", True) else None,
                "body": self._format_body(body) if self.config.get("log_body", True) and body else None
            }

            self._write_log(log_entry)

    def log_error(self, request_id: int, error: str):
        """Log an error."""
        with self.lock:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

            log_entry = {
                "id": request_id,
                "timestamp": timestamp,
                "type": "ERROR",
                "error": str(error)
            }

            self._write_log(log_entry)

    def _format_body(self, body: Optional[str]) -> Any:
        """Format body content, pretty-printing JSON if applicable."""
        if not body:
            return None

        max_length = self.config.get("max_body_length", 10000)

        # Try to parse as JSON for pretty printing
        if self.config.get("pretty_print_json", True):
            try:
                json_data = json.loads(body)
                return json_data
            except (json.JSONDecodeError, TypeError):
                pass

        # Return as string, truncated if needed
        if len(body) > max_length:
            return body[:max_length] + f"\n... (truncated, {len(body)} total chars)"
        return body

    def _write_log(self, log_entry: Dict):
        """Write log entry to file and console."""
        # Format for console
        console_output = self._format_console(log_entry)
        print(console_output, flush=True)

        # Write to file if configured
        if self.config.get("save_to_file", True) and self.log_file:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, indent=2, ensure_ascii=False))
                f.write("\n" + "="*80 + "\n\n")

    def _format_console(self, log_entry: Dict) -> str:
        """Format log entry for console output."""
        lines = []

        if log_entry["type"] == "REQUEST":
            lines.append(f"\n[{log_entry['timestamp']}] REQUEST #{log_entry['id']}")
            lines.append(f"  {log_entry['method']} {log_entry['url']}")

            if log_entry.get("headers"):
                lines.append("  Headers:")
                for key, value in log_entry["headers"].items():
                    lines.append(f"    {key}: {value}")

            if log_entry.get("body"):
                lines.append("  Body:")
                body_str = json.dumps(log_entry["body"], indent=4) if isinstance(log_entry["body"], dict) else str(log_entry["body"])
                for line in body_str.split('\n'):
                    lines.append(f"    {line}")

        elif log_entry["type"] == "RESPONSE":
            lines.append(f"\n[{log_entry['timestamp']}] RESPONSE #{log_entry['id']}")
            lines.append(f"  Status: {log_entry['status_code']} ({log_entry['duration_ms']}ms)")

            if log_entry.get("headers"):
                lines.append("  Headers:")
                for key, value in log_entry["headers"].items():
                    lines.append(f"    {key}: {value}")

            if log_entry.get("body"):
                lines.append("  Body:")
                body_str = json.dumps(log_entry["body"], indent=4) if isinstance(log_entry["body"], dict) else str(log_entry["body"])
                for line in body_str.split('\n'):
                    lines.append(f"    {line}")

        elif log_entry["type"] == "ERROR":
            lines.append(f"\n[{log_entry['timestamp']}] ERROR #{log_entry['id']}")
            lines.append(f"  {log_entry['error']}")

        return '\n'.join(lines)

    def get_stats(self) -> Dict:
        """Get logging statistics."""
        return {
            "total_requests": self.request_count,
            "log_file": str(self.log_file) if self.log_file else None
        }
