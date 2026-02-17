"""Command-line interface for Claude Proxy."""

import click
import sys
import subprocess
from pathlib import Path
from .config import Config
from .logger import ProxyLogger
from .proxy_server import ProxyServer


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Claude Proxy - HTTP debugging proxy with real-time logging.

    Intercept and log HTTP traffic between your browser and local applications.
    """
    pass


@cli.command()
@click.option('--target', '-t', required=True, help='Target URL (e.g., http://localhost:44308)')
@click.option('--port', '-p', type=int, help='Proxy port (default: 8888)')
@click.option('--name', '-n', help='Session name for logs (default: auto-generated)')
@click.option('--no-log-file', is_flag=True, help='Disable logging to file')
def start(target, port, name, no_log_file):
    """Start the proxy server.

    Example:
        claude-proxy start --target http://localhost:44308
        claude-proxy start -t http://localhost:3000 -p 8080
        claude-proxy start -t http://localhost:5000 --name my-debug-session
    """
    config = Config()

    # Use configured port if not specified
    if port is None:
        port = config.get("default_proxy_port", 8888)

    # Generate session name if not provided
    if name is None:
        from datetime import datetime
        name = datetime.now().strftime("session_%Y%m%d_%H%M%S")

    # Create logger
    log_file = None if no_log_file else config.get_log_file(name)
    logger = ProxyLogger(log_file=log_file, config=config)

    # Create and start proxy server
    proxy = ProxyServer(target, port, config, logger)

    try:
        proxy.run()
    except KeyboardInterrupt:
        click.echo("\n\nProxy server stopped.")
        stats = logger.get_stats()
        click.echo(f"\nStats: {stats['total_requests']} requests logged")
        if stats.get('log_file'):
            click.echo(f"Logs saved to: {stats['log_file']}")


@cli.command()
@click.option('--follow', '-f', is_flag=True, help='Follow log file (like tail -f)')
@click.option('--lines', '-n', type=int, default=50, help='Number of lines to show (default: 50)')
def logs(follow, lines):
    """View recent proxy logs.

    Example:
        claude-proxy logs
        claude-proxy logs --follow
        claude-proxy logs --lines 100
    """
    config = Config()
    logs_dir = config.logs_dir

    # Find most recent log file
    log_files = sorted(logs_dir.glob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)

    if not log_files:
        click.echo("No log files found.")
        return

    latest_log = log_files[0]
    click.echo(f"Reading: {latest_log}\n")

    if follow:
        # Follow the log file
        if sys.platform == 'win32':
            subprocess.run(['powershell', '-Command', f'Get-Content "{latest_log}" -Wait -Tail {lines}'])
        else:
            subprocess.run(['tail', '-f', '-n', str(lines), str(latest_log)])
    else:
        # Show last N lines
        if sys.platform == 'win32':
            subprocess.run(['powershell', '-Command', f'Get-Content "{latest_log}" -Tail {lines}'])
        else:
            subprocess.run(['tail', '-n', str(lines), str(latest_log)])


@cli.command()
def list():
    """List all log files."""
    config = Config()
    logs_dir = config.logs_dir

    log_files = sorted(logs_dir.glob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)

    if not log_files:
        click.echo("No log files found.")
        return

    click.echo("\nProxy Log Files:\n")
    for log_file in log_files:
        stat = log_file.stat()
        size_kb = stat.st_size / 1024
        from datetime import datetime
        mod_time = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        click.echo(f"  {log_file.name}")
        click.echo(f"    Size: {size_kb:.1f} KB")
        click.echo(f"    Modified: {mod_time}")
        click.echo()


@cli.command()
@click.argument('log_file', type=click.Path(exists=True), required=False)
def analyze(log_file):
    """Analyze logs and show patterns.

    If no log file is specified, analyzes the most recent one.

    Example:
        claude-proxy analyze
        claude-proxy analyze path/to/session.log
    """
    config = Config()

    if log_file:
        log_path = Path(log_file)
    else:
        # Find most recent log
        log_files = sorted(config.logs_dir.glob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not log_files:
            click.echo("No log files found.")
            return
        log_path = log_files[0]

    click.echo(f"Analyzing: {log_path}\n")

    # Read and parse log file
    import json
    entries = []

    with open(log_path, 'r', encoding='utf-8') as f:
        content = f.read()
        # Split by separator
        parts = content.split('='*80)
        for part in parts:
            part = part.strip()
            if part and part.startswith('{'):
                try:
                    entries.append(json.loads(part))
                except json.JSONDecodeError:
                    continue

    # Analyze
    requests = [e for e in entries if e.get('type') == 'REQUEST']
    responses = [e for e in entries if e.get('type') == 'RESPONSE']
    errors = [e for e in entries if e.get('type') == 'ERROR']

    click.echo("=== Summary ===")
    click.echo(f"Total Requests:  {len(requests)}")
    click.echo(f"Total Responses: {len(responses)}")
    click.echo(f"Total Errors:    {len(errors)}")
    click.echo()

    # Method breakdown
    methods = {}
    for req in requests:
        method = req.get('method', 'UNKNOWN')
        methods[method] = methods.get(method, 0) + 1

    click.echo("=== Methods ===")
    for method, count in sorted(methods.items(), key=lambda x: x[1], reverse=True):
        click.echo(f"  {method}: {count}")
    click.echo()

    # Status codes
    status_codes = {}
    for resp in responses:
        code = resp.get('status_code', 0)
        status_codes[code] = status_codes.get(code, 0) + 1

    click.echo("=== Status Codes ===")
    for code, count in sorted(status_codes.items()):
        click.echo(f"  {code}: {count}")
    click.echo()

    # Average response time
    durations = [r.get('duration_ms', 0) for r in responses if r.get('duration_ms')]
    if durations:
        avg_duration = sum(durations) / len(durations)
        click.echo(f"=== Performance ===")
        click.echo(f"  Average Response Time: {avg_duration:.2f}ms")
        click.echo(f"  Min: {min(durations):.2f}ms")
        click.echo(f"  Max: {max(durations):.2f}ms")
        click.echo()

    # Errors
    if errors:
        click.echo("=== Errors ===")
        for error in errors[:5]:  # Show first 5
            click.echo(f"  [{error.get('timestamp')}] {error.get('error')}")
        if len(errors) > 5:
            click.echo(f"  ... and {len(errors) - 5} more")
        click.echo()


@cli.command()
@click.option('--key', '-k', help='Configuration key to view/set')
@click.option('--value', '-v', help='Value to set (if key is provided)')
def config(key, value):
    """View or modify configuration.

    Example:
        claude-proxy config
        claude-proxy config --key default_proxy_port --value 9000
    """
    cfg = Config()

    if key and value:
        # Set configuration
        if value.lower() in ('true', 'false'):
            value = value.lower() == 'true'
        elif value.isdigit():
            value = int(value)

        cfg.set(key, value)
        click.echo(f"[OK] Set {key} = {value}")

    elif key:
        # Get specific configuration
        val = cfg.get(key)
        click.echo(f"{key} = {val}")

    else:
        # Show all configuration
        click.echo("\n=== Configuration ===\n")
        click.echo(f"  Config directory: {cfg.config_dir}")
        click.echo(f"  Logs directory: {cfg.logs_dir}")
        click.echo("\n  Settings:")

        for k, v in cfg.settings.items():
            click.echo(f"    {k}: {v}")

        click.echo()


@cli.command()
def init():
    """Initialize Claude Proxy configuration."""
    config = Config()

    click.echo("\n>>> Initializing Claude Proxy...\n")
    click.echo(f"  Config directory: {config.config_dir}")
    click.echo(f"  Logs directory: {config.logs_dir}")
    click.echo()
    click.echo("[OK] Claude Proxy initialized successfully!")
    click.echo()
    click.echo("Next steps:")
    click.echo("  1. Start a proxy: claude-proxy start --target http://localhost:44308")
    click.echo("  2. Point your browser to: http://localhost:8888")
    click.echo("  3. View logs: claude-proxy logs --follow")
    click.echo()


def main():
    """Entry point for the CLI."""
    cli()


if __name__ == '__main__':
    main()
