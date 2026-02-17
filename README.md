# Claude Proxy

**HTTP debugging proxy with real-time logging for Claude Code**

Intercept and log all HTTP traffic between your browser and local applications. Perfect for debugging, analyzing, and letting Claude help you fix issues in real-time!

## Features

- 🔍 **HTTP Proxy** - Sits between browser and your local app
- 📝 **Real-Time Logging** - See every request/response as it happens
- 🎯 **Pretty JSON** - Automatically formats JSON responses
- 📊 **Analytics** - Analyze request patterns, status codes, timing
- 🤖 **Claude Integration** - Claude can read and analyze logs
- ⚡ **Fast** - Minimal overhead, threaded requests
- 🔧 **Configurable** - Control what gets logged and how

## Installation

```bash
# Clone the repository
git clone https://github.com/kysu1313/claude-proxy.git
cd claude-proxy

# Install
pip install -e .

# Initialize
python -m claude_proxy.cli init
```

## Quick Start

```bash
# Start proxy for your local app
python -m claude_proxy.cli start --target http://localhost:44308

# Now browse to: http://localhost:8888 instead of localhost:44308
# All traffic will be logged in real-time!

# View logs in another terminal
python -m claude_proxy.cli logs --follow

# Analyze the logs
python -m claude_proxy.cli analyze
```

## Usage

### Start Proxy Server

```bash
# Basic usage
python -m claude_proxy.cli start --target http://localhost:44308

# Custom proxy port
python -m claude_proxy.cli start -t http://localhost:3000 -p 9000

# Named session
python -m claude_proxy.cli start -t http://localhost:5000 --name my-debug-session

# Without file logging (console only)
python -m claude_proxy.cli start -t http://localhost:8080 --no-log-file
```

### View Logs

```bash
# Show last 50 lines
python -m claude_proxy.cli logs

# Follow logs (like tail -f)
python -m claude_proxy.cli logs --follow

# Show last 100 lines
python -m claude_proxy.cli logs --lines 100

# List all log files
python -m claude_proxy.cli list
```

### Analyze Traffic

```bash
# Analyze most recent session
python -m claude_proxy.cli analyze

# Analyze specific log file
python -m claude_proxy.cli analyze path/to/session.log
```

Shows:
- Total requests/responses/errors
- HTTP methods breakdown
- Status codes distribution
- Average/min/max response times
- Error details

### Configuration

```bash
# View all settings
python -m claude_proxy.cli config

# Change default proxy port
python -m claude_proxy.cli config --key default_proxy_port --value 9000

# Disable JSON pretty-printing
python -m claude_proxy.cli config --key pretty_print_json --value false
```

## How It Works

```
Your Browser (localhost:8888)
    ↓
  Claude Proxy (logs everything)
    ↓ forwards to
  Your App (localhost:44308)
    ↓
  Logs → Claude analyzes
```

### Example Log Output

```
[2024-02-14 14:30:15.123] REQUEST #1
  GET http://localhost:44308/api/users
  Headers:
    User-Agent: Mozilla/5.0...
    Accept: application/json

[2024-02-14 14:30:15.234] RESPONSE #1
  Status: 200 (111.23ms)
  Headers:
    Content-Type: application/json
  Body:
    {
      "users": [
        {
          "id": 1,
          "name": "John Doe",
          "email": "john@example.com"
        }
      ]
    }
```

## Use Cases

### 1. Debug API Calls

```bash
# Start proxy
python -m claude_proxy.cli start -t http://localhost:3000

# Browse your app at localhost:8888
# See every API call in real-time!
```

### 2. Analyze Performance

```bash
# After using your app
python -m claude_proxy.cli analyze

# See:
# - Which endpoints are slow
# - Which return errors
# - Request patterns
```

### 3. Let Claude Help Debug

```bash
# In one terminal: run proxy
python -m claude_proxy.cli start -t http://localhost:5000

# In Claude Code: read the logs
# Claude can:
# - Identify error patterns
# - Suggest fixes for failed requests
# - Analyze performance bottlenecks
# - Spot security issues
```

### 4. Test API Integration

```bash
# Proxy to external API locally
python -m claude_proxy.cli start -t https://api.example.com

# See exactly what your app is sending/receiving
```

## Configuration Options

Edit `~/.claude-proxy/config.json` or use CLI:

| Setting | Default | Description |
|---------|---------|-------------|
| `default_proxy_port` | 8888 | Default port for proxy server |
| `log_requests` | true | Log request details |
| `log_responses` | true | Log response details |
| `log_headers` | true | Include headers in logs |
| `log_body` | true | Include request/response bodies |
| `pretty_print_json` | true | Format JSON for readability |
| `max_body_length` | 10000 | Max characters to log from body |
| `save_to_file` | true | Save logs to file |

## File Locations

- **Config**: `~/.claude-proxy/config.json`
- **Logs**: `~/.claude-proxy/logs/`
- **Windows**: `C:\Users\YourName\.claude-proxy\`
- **macOS/Linux**: `~/.claude-proxy/`

## Advanced Features

### Special Endpoints

The proxy provides special endpoints:

```bash
# Health check
curl http://localhost:8888/__proxy__/health

# Statistics
curl http://localhost:8888/__proxy__/stats
```

### Integration with Claude

```python
# In Claude Code, you can:

# 1. Read recent logs
logs = read_file("~/.claude-proxy/logs/session_*.log")

# 2. Analyze patterns
# Claude can identify:
# - Repeated errors
# - Slow endpoints
# - Missing error handling
# - Security issues

# 3. Suggest fixes
# Based on the logs, Claude can suggest:
# - Code changes
# - Configuration updates
# - Performance improvements
```

## Tips

### Browser Setup

Point your browser to the proxy port instead of your app's port:

- **App runs on:** `http://localhost:44308`
- **Browse to:** `http://localhost:8888`

Everything else stays the same!

### Multiple Sessions

Run multiple proxies on different ports:

```bash
# Terminal 1: Frontend (port 3000 → proxy 8888)
python -m claude_proxy.cli start -t http://localhost:3000 -p 8888

# Terminal 2: Backend (port 5000 → proxy 8889)
python -m claude_proxy.cli start -t http://localhost:5000 -p 8889
```

### Real-Time Debugging

```bash
# Terminal 1: Run proxy with logging
python -m claude_proxy.cli start -t http://localhost:44308

# Terminal 2: Follow logs
python -m claude_proxy.cli logs --follow

# Terminal 3: Use Claude Code
# Claude can read the log file and help debug issues in real-time!
```

## Troubleshooting

### Port Already in Use

```bash
# Use a different port
python -m claude_proxy.cli start -t http://localhost:44308 -p 9000
```

### Connection Refused

Make sure your target app is running:
```bash
# Check if app is running
curl http://localhost:44308
```

### Logs Not Saving

```bash
# Check config
python -m claude_proxy.cli config

# Ensure save_to_file is true
python -m claude_proxy.cli config --key save_to_file --value true
```

## Examples

### Example 1: Debug a React App

```bash
# React dev server runs on :3000
# Start proxy
python -m claude_proxy.cli start -t http://localhost:3000 -p 8888

# Browse to localhost:8888
# See all API calls your React app makes!
```

### Example 2: Debug ASP.NET App

```bash
# ASP.NET runs on :44308
python -m claude_proxy.cli start -t http://localhost:44308

# Browse to localhost:8888
# See all requests, including API calls
```

### Example 3: Analyze Performance

```bash
# Run your app through the proxy
python -m claude_proxy.cli start -t http://localhost:5000

# Use your app normally
# Stop proxy (Ctrl+C)

# Analyze
python -m claude_proxy.cli analyze

# See average response times, slow endpoints, etc.
```

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please open an issue or PR.

## Links

- **Repository:** https://github.com/kysu1313/claude-proxy
- **Issues:** https://github.com/kysu1313/claude-proxy/issues

---

**Happy debugging!** 🚀
