# Claude Proxy - Quick Start

## What is This?

**Claude Proxy** sits between your browser and your local web app, logging every HTTP request/response so Claude can help you debug in real-time.

```
Browser → Proxy (logs everything) → Your App
              ↓
          Claude reads logs
```

## Installation

```powershell
cd C:\Users\ksups\PROGRAMS\python\claude-proxy
pip install -e .
python -m claude_proxy.cli init
```

## Basic Usage

### 1. Start the Proxy

```powershell
# Your app runs on localhost:44308
# Start proxy
python -m claude_proxy.cli start --target http://localhost:44308

# Output:
# ============================================================
# Claude Proxy Server Starting
# ============================================================
#   Proxy URL:  http://localhost:8888
#   Target URL: http://localhost:44308
#   Log File:   C:\Users\...\logs\session_20240214_143022.log
# ============================================================
```

### 2. Use Your Browser

Instead of going to `http://localhost:44308`, go to:
```
http://localhost:8888
```

Everything works the same, but all traffic is logged!

### 3. View Logs in Real-Time

Open another terminal:

```powershell
python -m claude_proxy.cli logs --follow
```

You'll see:
```
[2024-02-14 14:30:15.123] REQUEST #1
  GET http://localhost:44308/api/users
  Headers:
    Accept: application/json

[2024-02-14 14:30:15.234] RESPONSE #1
  Status: 200 (111ms)
  Body:
    {
      "users": [
        {"id": 1, "name": "John"}
      ]
    }
```

### 4. Let Claude Analyze

The logs are saved to a file (path shown when proxy starts).

In Claude Code, you can:

```
"Read the proxy log file and tell me why my API requests are failing"
```

Claude can see:
- Every request URL, method, headers, body
- Every response status, headers, body
- Timing information
- Error messages

## Common Commands

```powershell
# Start proxy
python -m claude_proxy.cli start -t http://localhost:44308

# Start on different proxy port
python -m claude_proxy.cli start -t http://localhost:3000 -p 9000

# View live logs
python -m claude_proxy.cli logs --follow

# Analyze traffic
python -m claude_proxy.cli analyze

# List all log files
python -m claude_proxy.cli list

# View configuration
python -m claude_proxy.cli config
```

## Real Example

### Debugging a Login Issue

```powershell
# 1. Start proxy
python -m claude_proxy.cli start -t http://localhost:44308 --name login-debug
```

```powershell
# 2. In browser: go to http://localhost:8888
# Try to login (and it fails)
```

```powershell
# 3. Check logs
python -m claude_proxy.cli logs --follow

# You see:
# [14:30:15] REQUEST #5
#   POST http://localhost:44308/api/auth/login
#   Body: {"username": "test", "password": "wrong"}
#
# [14:30:15] RESPONSE #5
#   Status: 401 (23ms)
#   Body: {"error": "Invalid credentials"}
```

```powershell
# 4. Ask Claude
# In Claude Code: "Read ~/.claude-proxy/logs/login-debug_*.log"
# "Why is the login failing?"
```

Claude sees:
- The request body (username/password)
- The 401 response
- The error message

And can suggest:
- Check if the password is correct
- Verify the username exists
- Look at server-side validation
- etc.

## Tips

### Shortcut with Batch File

```powershell
# Use the batch wrapper
cd C:\Users\ksups\PROGRAMS\python\claude-proxy
.\run.bat start -t http://localhost:44308
.\run.bat logs --follow
```

### Multiple Apps

```powershell
# Frontend proxy (port 3000 → 8888)
python -m claude_proxy.cli start -t http://localhost:3000 -p 8888

# Backend proxy (port 5000 → 8889)
python -m claude_proxy.cli start -t http://localhost:5000 -p 8889
```

### Integration with Claude Multi

Add to your `~/.claude-multi/shared/CLAUDE.md`:

```markdown
## Debugging with Claude Proxy

When debugging HTTP issues:
1. Start claude-proxy with: python -m claude_proxy.cli start -t http://localhost:44308
2. Browse to localhost:8888 instead of localhost:44308
3. Check logs at: ~/.claude-proxy/logs/
4. Ask me to analyze the logs
```

Now every Claude session knows about the proxy!

## What Gets Logged

For each request/response:
- ✅ URL and method (GET, POST, etc.)
- ✅ Headers (User-Agent, Content-Type, etc.)
- ✅ Request body (JSON, form data, etc.)
- ✅ Response status (200, 404, 500, etc.)
- ✅ Response body (HTML, JSON, etc.)
- ✅ Timing (how long it took)
- ✅ Errors (if any)

## Configuration

```powershell
# View all settings
python -m claude_proxy.cli config

# Change default port
python -m claude_proxy.cli config --key default_proxy_port --value 9000

# Disable body logging (faster, smaller logs)
python -m claude_proxy.cli config --key log_body --value false
```

## Troubleshooting

### Port Already in Use

```powershell
# Use a different port
python -m claude_proxy.cli start -t http://localhost:44308 -p 9000
```

### Can't Connect to Target

Make sure your app is running:
```powershell
curl http://localhost:44308
```

### Logs Not Saving

```powershell
# Check config
python -m claude_proxy.cli config

# Make sure save_to_file is true
python -m claude_proxy.cli config --key save_to_file --value true
```

## Next Steps

- Read `README.md` for full documentation
- Read `EXAMPLES.md` for real-world scenarios
- Start debugging! 🐛

---

**You're ready!** Start your app, start the proxy, point your browser to port 8888, and let Claude help you debug! 🚀
