# Claude Proxy - Examples

## Example 1: Basic Web App Debugging

### Scenario
You have a web app running on `localhost:44308` and you want to see all HTTP traffic.

### Steps

```bash
# 1. Start the proxy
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

```bash
# 2. In your browser, go to:
http://localhost:8888

# Instead of:
http://localhost:44308
```

```bash
# 3. Watch real-time logs
python -m claude_proxy.cli logs --follow
```

### What You See

```
[2024-02-14 14:30:15.123] REQUEST #1
  GET http://localhost:44308/

[2024-02-14 14:30:15.234] RESPONSE #1
  Status: 200 (111ms)
  Body:
    <!DOCTYPE html>...

[2024-02-14 14:30:16.456] REQUEST #2
  GET http://localhost:44308/api/data

[2024-02-14 14:30:16.567] RESPONSE #2
  Status: 200 (111ms)
  Body:
    {
      "items": [...]
    }
```

## Example 2: Debug API Errors

### Scenario
Your frontend is getting 500 errors from the API, but you can't figure out why.

### Steps

```bash
# Start proxy
python -m claude_proxy.cli start -t http://localhost:5000 --name api-debug
```

### Use Your App
Click around, trigger the error.

### Check Logs

```bash
# Analyze the session
python -m claude_proxy.cli analyze

# Output:
# === Status Codes ===
#   200: 45
#   500: 3  ← Found the errors!
#
# === Errors ===
#   [2024-02-14 14:31:22] POST /api/users failed
```

### Let Claude Help

```bash
# In Claude Code, read the log file
# Location shown when proxy started:
# ~/.claude-proxy/logs/api-debug_20240214_143022.log
```

Ask Claude:
> "I have errors in this log file. Can you identify the pattern and suggest a fix?"

Claude can see:
- Which endpoints are failing
- Request payloads that cause errors
- Error messages from responses
- Patterns in failed requests

## Example 3: Performance Analysis

### Scenario
Your app feels slow. Which endpoints are the bottleneck?

### Steps

```bash
# 1. Start proxy
python -m claude_proxy.cli start -t http://localhost:3000 --name performance-test
```

```bash
# 2. Use your app normally for a few minutes
```

```bash
# 3. Analyze performance
python -m claude_proxy.cli analyze

# Output:
# === Performance ===
#   Average Response Time: 245.67ms
#   Min: 12.34ms
#   Max: 3456.78ms  ← Something is very slow!
```

### Find the Slow Endpoint

Read the log file in Claude Code:

```python
# Claude can identify:
# "The slowest requests are all POST /api/upload"
# "Average upload time: 3200ms"
# "Suggestion: Add progress feedback or optimize file handling"
```

## Example 4: Multiple Services

### Scenario
You have a frontend (port 3000) and backend (port 5000) and want to monitor both.

### Steps

```bash
# Terminal 1: Frontend proxy
python -m claude_proxy.cli start -t http://localhost:3000 -p 8888 --name frontend

# Terminal 2: Backend proxy
python -m claude_proxy.cli start -t http://localhost:5000 -p 8889 --name backend

# Terminal 3: Watch frontend logs
python -m claude_proxy.cli logs --follow

# Terminal 4: Watch backend logs
# (Will need to specify which log file, or just check both)
```

Now:
- Browse frontend at `localhost:8888`
- Frontend calls backend at `localhost:8889`
- Both logged separately!

## Example 5: Testing API Integration

### Scenario
You're integrating with a third-party API and want to see exact requests/responses.

### Steps

```bash
# Proxy to the external API
python -m claude_proxy.cli start -t https://api.example.com -p 8888
```

```bash
# Update your app config to call localhost:8888 instead
# For testing only!
```

Now you can see:
- Exact request headers your app sends
- Exact response the API returns
- Error messages
- Authentication headers

## Example 6: Share Logs with Claude

### Scenario
You found a bug, want Claude to help diagnose it.

### Steps

```bash
# 1. Reproduce the bug with proxy running
python -m claude_proxy.cli start -t http://localhost:44308 --name bug-reproduction
```

```bash
# 2. Trigger the bug in your app
```

```bash
# 3. Get the log file path
python -m claude_proxy.cli list

# Output:
#   bug-reproduction_20240214_143022.log
#   Size: 45.3 KB
#   Modified: 2024-02-14 14:35:22
```

```bash
# 4. In Claude Code, read the log
```

Ask Claude:
> "I have a bug where users can't log in. Here's the proxy log showing the failed request. What's wrong?"

Claude sees the exact:
- Request payload
- Response status and body
- Headers
- Timing

And can suggest:
- What the error means
- What to fix in your code
- How to prevent it

## Example 7: Real-Time Debugging Session

### Setup

```bash
# Terminal 1: Proxy
python -m claude_proxy.cli start -t http://localhost:44308

# Terminal 2: Live logs
python -m claude_proxy.cli logs --follow

# Terminal 3: Claude Code
# Open the log file
```

### Workflow

1. **You:** Use your app, something breaks
2. **Terminal 2:** See the failed request immediately
3. **Terminal 3:** Ask Claude: "The request at 14:32:15 failed with 401. Why?"
4. **Claude:** Reads the log, sees the request had no auth header
5. **Claude:** "The request is missing the Authorization header. Add it in your fetch() call."
6. **You:** Fix the code, try again
7. **Terminal 2:** See the new request succeeds!

## Example 8: Automated Testing

### Scenario
Run your test suite through the proxy to log all API calls.

### Steps

```bash
# Start proxy
python -m claude_proxy.cli start -t http://localhost:5000 -p 8888 --name test-run

# Configure tests to use localhost:8888

# Run tests
npm test

# Analyze what happened
python -m claude_proxy.cli analyze
```

Now you can see:
- Which endpoints tests hit
- What data they send
- All responses
- Any errors

## Example 9: JSON API Debugging

### Scenario
Your API returns complex JSON, want to see it formatted.

### Proxy automatically pretty-prints JSON!

```
[2024-02-14 14:30:15.234] RESPONSE #1
  Status: 200 (111.23ms)
  Body:
    {
      "user": {
        "id": 123,
        "name": "John Doe",
        "profile": {
          "email": "john@example.com",
          "phone": "+1234567890"
        },
        "preferences": {
          "theme": "dark",
          "notifications": true
        }
      }
    }
```

Much easier to read than:
```
{"user":{"id":123,"name":"John Doe","profile":{"email":"john@example.com"...
```

## Example 10: Configuration Changes

### Disable Body Logging (for performance)

```bash
python -m claude_proxy.cli config --key log_body --value false
```

Now logs only show:
- Request URL and method
- Response status
- Headers
- No body content (faster, smaller logs)

### Reduce Max Body Length

```bash
# Only log first 1000 chars of body
python -m claude_proxy.cli config --key max_body_length --value 1000
```

Good for logging large responses without filling up disk.

---

## Tips

### Quick Commands

```bash
# Start with short flags
python -m claude_proxy.cli start -t http://localhost:44308 -p 8888 -n my-session

# Analyze latest
python -m claude_proxy.cli analyze

# Follow logs
python -m claude_proxy.cli logs -f
```

### Integration with Claude Multi

Combine with claude-multi for powerful debugging:

```bash
# Start claude-multi session with proxy logs
cd myproject
python -m claude_multi.cli start . --instructions ~/proxy-debugging.md

# In ~/proxy-debugging.md:
# "When debugging, check the proxy logs at ~/.claude-proxy/logs/"
# "Use claude-proxy to intercept HTTP traffic"
```

Now Claude knows about your proxy setup automatically!

---

**Happy debugging!** 🔍
