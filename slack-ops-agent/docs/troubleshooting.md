# Troubleshooting Guide

Common issues and proven solutions for Slack Ops Agent.

---

## Startup Issues

### Bot Won't Start

**Error Message:**
```
ModuleNotFoundError: No module named 'anthropic'
```

**Cause:** Dependencies not installed

**Solution:**
```bash
# Activate virtual environment first
. venv\Scripts\Activate.ps1  # Windows PowerShell
source venv/Scripts/activate  # Git Bash / Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Try again
python main.py
```

---

**Error Message:**
```
ConfigError: missing required environment variable: SLACK_BOT_TOKEN
```

**Cause:** `.env` file missing or incomplete

**Solution:**
```bash
# Copy template
cp .env.example .env

# Edit with your actual values
nano .env
# Or use your editor: code .env

# Verify all required variables are set
python -c "from config import settings; print('✓ Config valid')"

# Then restart
python main.py
```

---

**Error Message:**
```
Socket Mode connection failed: Connection refused
```

**Cause:** Slack tokens invalid or expired

**Solution:**
1. Go to Slack workspace → Settings → Install App
2. Check `SLACK_BOT_TOKEN` is correct (starts with `xoxb-`)
3. Check `SLACK_APP_TOKEN` is correct (starts with `xapp-`)
4. Regenerate tokens if uncertain
5. Update `.env` with new tokens
6. Restart bot

---

## Runtime Issues

### Bot Responds But Says "I don't have documentation on this"

**Cause 1:** Documents not synced to Pinecone

**Solution:**
```bash
# Check if documents were synced
python scripts/sync_documents.py

# Output should show:
# [info] Loading documents from knowledge_base/
# [info] Loaded 7 documents
# [info] Created 42 chunks
# [info] Syncing to Pinecone...
# [success] Documents synced

# If sync failed, check:
# 1. Markdown files exist in knowledge_base/ folder
# 2. PINECONE_API_KEY is correct in .env
# 3. Pinecone index exists
```

**Cause 2:** Query doesn't match documents well

**Solution:**
```bash
# Test the RAG search directly
python -c "
import asyncio
from agents.rag_agent import RAGAgent

async def test():
    rag = RAGAgent()
    response = await rag.answer('How do I set up VPN on Mac?', top_k=5)
    print('Has knowledge:', response.has_knowledge)
    print('Sources:', len(response.sources))

asyncio.run(test())
"

# If no sources, documents may not be indexed
# Run sync_documents.py again
```

---

### Bot Doesn't Respond at All

**Check:**
1. Bot is running: Terminal should show no errors
2. Bot is in the channel: `/invite @SlackOpsAgent` to channel
3. Message wasn't rate-limited

**Solution:**
```bash
# Check logs for errors
# Look for [error] messages in terminal output

# Run health check
python scripts/health_check.py

# All should show [PASS]
# [PASS] Anthropic API
# [PASS] Pinecone Index
# [PASS] Slack Workspace
# [PASS] Jira Integration
# [PASS] OpenAI Embeddings
```

---

### Rate Limiting: "You are sending messages too quickly"

**Cause:** User sending messages faster than rate limit allows

**Solution:**

**Option 1: User should just wait**
- Default: 10 messages per 60 seconds
- Message won't be lost, will be processed when ready

**Option 2: Increase rate limit (if too strict)**
```python
# In utils/security.py, change:
rate_limiter = RateLimiter(
    rate=10,        # Messages per window
    window=60       # Seconds
)

# To:
rate_limiter = RateLimiter(
    rate=20,        # Increase this
    window=60       # Keep or increase
)
```

Then restart bot.

---

## Jira Integration Issues

### Jira Tickets Not Creating

**Error Message:**
```
Failed to create Jira ticket error=JiraError HTTP 400
The target project doesn't exist or you don't have permission
```

**Cause 1:** `JIRA_PROJECT_KEY` is wrong

**Solution:**
1. Go to your Jira instance: https://yourcompany.atlassian.net
2. Go to project settings
3. Find the project key (e.g., `KAN`, `IT`, `ITOPS`)
4. Update `.env`:
   ```
   JIRA_PROJECT_KEY=KAN
   ```
5. Restart bot

**Cause 2:** Email doesn't match token creator

**Error Message:**
```
JiraError HTTP 401 Unauthorized
Invalid username, password, or API token
```

**Solution:**
1. Find the email that created the API token
2. Verify it matches `JIRA_EMAIL` in `.env`
   - Check for typos, especially dots in email
   - Example wrong: `angelpelausa@gmail.com`
   - Example right: `angel.pelausa@gmail.com`
3. Update `.env` if needed
4. Restart bot

---

**Error Message:**
```
JiraError HTTP 400 Specify a valid issue type
```

**Cause:** Issue type doesn't exist in your project

**Solution:**
1. Verify issue type in code is set to valid value:
   ```python
   # In tools/jira_tools.py:
   "issuetype": {"name": "Task"},  # This must be valid
   ```

2. Check which issue types your Jira project supports:
   - Jira → Create issue → Issue Type dropdown
   - Common: Task, Bug, Story, Incident

3. If "Task" doesn't exist, update code:
   ```python
   # Change to a type that exists:
   "issuetype": {"name": "Bug"},
   ```

4. Restart bot

---

**Error Message:**
```
JiraError HTTP 400 Please select a valid user
```

**Cause:** `JIRA_ONCALL_ASSIGNEE` is invalid

**Solution 1: Leave it blank (recommended)**
```
JIRA_ONCALL_ASSIGNEE=
# Tickets will use project default assignee
```

**Solution 2: Use valid account ID**
1. Go to Jira → Profile → Account ID (shown at top)
2. Copy the account ID (long string)
3. Update `.env`:
   ```
   JIRA_ONCALL_ASSIGNEE=712020:fb0c9229-625c-4e61-a95c-dee67062faa3
   ```
4. Restart bot

---

**Tickets created in "Done" status instead of "To Do"**

**Cause:** Default workflow status is "Done"

**Solution:** Already fixed in current code
- `jira_tools.py` has transition logic
- Tickets should auto-transition to "To Do"
- If not working, check logs for transition errors

---

## Authentication Issues

### Password Reset Fails

**Error Message:**
```
Tool execution failed error=External API error: reset_user_password
```

**Cause 1:** Auth API not configured

**Solution:**
1. Check if Auth API is configured:
   ```
   AUTH_API_BASE_URL=...
   AUTH_API_KEY=...
   ```

2. If blank, that's OK - bot escalates instead
   - This is expected behavior
   - Escalation works fine

3. If you have Auth API, verify:
   - URL is correct and accessible
   - API key is valid
   - API endpoint works

**Cause 2:** User doesn't exist

**Error from logs:**
```
User not found: test@company.com
```

**Solution:**
- Verify email exists in system
- Check if it's the right email domain

---

### "X-Seraph-Loginreason: AUTHENTICATED_FAILED"

**Cause:** Jira credentials are invalid

**Solution:**
1. Verify `JIRA_EMAIL` is exactly correct:
   ```bash
   echo $env:JIRA_EMAIL  # PowerShell
   echo $JIRA_EMAIL      # Bash
   ```

2. Verify `JIRA_API_TOKEN` hasn't expired:
   - Jira → Profile → Security → API Tokens
   - Check "Last accessed" date
   - If very old, regenerate

3. Test connection:
   ```bash
   python -c "
   from jira import JIRA
   from config import settings
   jira = JIRA(settings.jira_url, basic_auth=(settings.jira_email, settings.jira_api_token))
   print('Connected successfully')
   "
   ```

---

## API Rate Limiting Issues

### Anthropic Rate Limit Error

**Error Message:**
```
RateLimitError: 429 Too Many Requests
```

**Cause:** Exceeded Claude API quota

**Solution:**
1. Check API usage: [console.anthropic.com](https://console.anthropic.com)
2. Upgrade API plan if needed
3. Reduce message frequency temporarily
4. Consider caching responses for common questions

---

### Pinecone Rate Limit

**Error Message:**
```
requests.exceptions.HTTPError: 429 Client Error
```

**Cause:** Too many Pinecone requests

**Solution:**
1. Free tier: Unlimited requests
2. If paid tier: Check usage limits
3. Batch document uploads instead of individual
4. Contact Pinecone support if legitimate usage

---

## Document & RAG Issues

### Documents not appearing in search

**Cause 1:** Documents not synced

**Solution:**
```bash
python scripts/sync_documents.py

# Check output for errors
# Should see: "Upserting X vectors to Pinecone"
```

**Cause 2:** Documents in wrong folder

**Solution:**
```bash
# Check files are in knowledge_base/
ls knowledge_base/

# Should see:
# 01-vpn-setup.md
# 02-password-reset.md
# ... etc
```

**Cause 3:** Pinecone index is empty

**Solution:**
```bash
# Check Pinecone dashboard
# Go to: app.pinecone.io → Your index
# Should show vector count > 0

# If empty, run sync again:
python scripts/sync_documents.py
```

---

### RAG returns irrelevant documents

**Cause:** Documents poorly matched to query

**Solution:**
```python
# In message_handler.py, adjust similarity threshold:

# From:
rag_response = await _rag_agent.answer(
    question=text,
    top_k=8,
    min_score=0.55,  # Lower = more lenient
)

# To (more strict):
min_score=0.65,  # Only very relevant docs

# Or (more lenient):
min_score=0.45,  # Include somewhat relevant docs
```

---

## Escalation Issues

### Issues escalate when they shouldn't

**Cause:** Frustration threshold too low

**Solution:**
```python
# In config.py, increase threshold:
FRUSTRATION_THRESHOLD = 0.7  # Original
FRUSTRATION_THRESHOLD = 0.85  # More tolerant
```

---

### Issues don't escalate when they should

**Cause:** Thresholds too high

**Solution:**
```python
# In config.py, lower thresholds:
MAX_RETRIES_BEFORE_ESCALATION = 3  # Original
MAX_RETRIES_BEFORE_ESCALATION = 2  # Lower threshold
```

---

### Security keywords not triggering escalation

**Cause:** Keywords not in AUTO_ESCALATE_KEYWORDS

**Solution:**
```python
# In agents/escalation_agent.py, add keywords:
AUTO_ESCALATE_KEYWORDS = {
    "breach", "hacked", "ransomware",
    "your_new_keyword",  # Add here
}

# Restart bot
```

---

## Slack Integration Issues

### Bot not invited to channel

**Error:** Bot doesn't respond to messages

**Solution:**
```
In Slack channel:
/invite @SlackOpsAgent

# Or: Right-click bot name → Open direct message
```

---

### Bot responds in wrong channel

**Cause:** Channel ID misconfigured

**Solution:**
1. Get correct channel ID:
   - Slack → Right-click channel → View details → Scroll to ID
   
2. Update `.env`:
   ```
   SLACK_IT_CHANNEL_ID=C0XXXXXXX
   SLACK_ONCALL_CHANNEL_ID=C0XXXXXXX
   SLACK_AUDIT_CHANNEL_ID=C0XXXXXXX
   ```

3. Restart bot

---

### Socket Mode connection drops

**Error Message:**
```
Socket Mode connection closed: 1000
```

**Cause:** Network interruption or Slack maintenance

**Solution:** Bot auto-reconnects
- Check logs show "Socket Mode connected" again
- If not, restart bot: `python main.py`

---

## Performance Issues

### Bot response is slow (>10 seconds)

**Check latency of each component:**

```bash
# 1. Test Anthropic API
time curl https://api.anthropic.com/v1/status

# 2. Test Pinecone
python -c "
from vector_db.pinecone_setup import get_index
import time
start = time.time()
index = get_index()
print(f'Pinecone latency: {time.time()-start:.2f}s')
"

# 3. Test Jira
time curl -u user:token https://company.atlassian.net/rest/api/2/myself
```

**If any service is slow:**
- Check your internet connection
- Check service status page
- Optimize Pinecone query (reduce top_k from 8 to 5)

---

### Memory usage keeps growing

**Cause:** In-memory conversation history growing unbounded

**Solution (temporary):**
```python
# In message_handler.py, reduce history:
MAX_HISTORY_MESSAGES = 20  # Original
MAX_HISTORY_MESSAGES = 10  # Smaller
```

**Solution (proper):** Deploy to Render or use Redis (see deployment.md)

---

## Windows-Specific Issues

### Command not found: `python`

**Cause:** Python not in PATH

**Solution:**
```powershell
# Use full path
"C:\Python311\python.exe" main.py

# Or reinstall Python and check "Add to PATH"
```

---

### Virtual environment won't activate

**Error:**
```
cannot be loaded because running scripts is disabled
```

**Solution:**
```powershell
# Allow script execution for this session only
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process

# Then activate
. venv\Scripts\Activate.ps1
```

---

### Emoji encoding error

**Error:**
```
UnicodeEncodeError: 'cp1252' codec can't encode character
```

**Solution:**
1. Edit `health_check.py`
2. Remove all emoji characters
3. Use text instead: ✅ → [PASS], ❌ → [FAIL]

---

## Docker Issues

### Container won't start

**Check logs:**
```bash
docker-compose logs slack-ops-agent

# Look for [error] messages
```

**Solution:**
```bash
# Rebuild image
docker-compose build --no-cache

# Start fresh
docker-compose up -d
```

---

### Port already in use

**Error:**
```
Error response from daemon: Ports are not available
```

**Solution:**
```bash
# Find what's using port
lsof -i :5000  # Mac/Linux
netstat -ano | findstr :5000  # Windows

# Kill the process or change port in docker-compose.yml
```

---

## Debugging

### Enable Debug Logging

```python
# In config.py, change:
LOG_LEVEL = "INFO"

# To:
LOG_LEVEL = "DEBUG"

# Restart bot
python main.py
```

Now logs show detailed information.

---

### View Raw Bot Conversation History

```bash
# All messages are logged to terminal
# Ctrl+C to stop bot (don't worry, logs are saved)

# To find specific error:
python main.py 2>&1 | grep "error"
```

---

### Test Individual Components

```bash
# Test Slack connection
python -c "
from slack_bolt import App
from config import settings
app = App(token=settings.slack_bot_token)
print('✓ Slack connected')
"

# Test Jira connection
python -c "
from tools.jira_tools import _get_jira
jira = _get_jira()
print('✓ Jira connected')
"

# Test RAG pipeline
python -c "
import asyncio
from agents.rag_agent import RAGAgent
async def test():
    rag = RAGAgent()
    response = await rag.answer('test')
    print('✓ RAG pipeline works')
asyncio.run(test())
"
```

---

## Health Check Interpretation

Running `python scripts/health_check.py`:

```
[PASS] Anthropic API ✓
[PASS] Pinecone Index ✓
[PASS] Slack Workspace ✓
[PASS] Jira Integration ✓
[PASS] OpenAI Embeddings ✓

All systems operational!
```

If any fail:

| Failed Component | Fix |
|---|---|
| Anthropic API | Check `ANTHROPIC_API_KEY` |
| Pinecone Index | Check `PINECONE_API_KEY`, run `sync_documents.py` |
| Slack Workspace | Check `SLACK_BOT_TOKEN`, `SLACK_APP_TOKEN` |
| Jira Integration | Check Jira credentials, project key |
| OpenAI Embeddings | Check `OPENAI_API_KEY` |

---

## Still Stuck?

1. **Check logs carefully**
   - Error messages usually explain the issue
   - Search the error in this guide

2. **Run health check**
   ```bash
   python scripts/health_check.py
   ```

3. **Check `.env` file**
   - All required variables set?
   - No typos?
   - No extra spaces?

4. **Restart everything**
   ```bash
   # Stop bot (Ctrl+C)
   # Reactivate venv
   # Run: python main.py
   ```

5. **Check GitHub issues**
   - Someone may have had same problem

6. **Review logs**
   - Every error is logged
   - Look for `[error]` lines

---

## Getting Help

When reporting an issue, include:

1. **Error message** (exact text)
2. **Steps to reproduce** (what did you do?)
3. **Environment**:
   ```bash
   python --version
   pip show anthropic slack-bolt
   ```
4. **Log output** (paste relevant lines)
5. **Configuration** (REDACT secrets!)

---

## Common Solutions Checklist

- [ ] Restarted bot?
- [ ] Checked `.env` file?
- [ ] Ran health check?
- [ ] Verified all API tokens?
- [ ] Synced documents?
- [ ] Checked logs for `[error]`?
- [ ] Increased log level to DEBUG?

---

**Still need help?** Review `deployment.md`, `configuration-reference.md`, and `prompt-tuning.md` for comprehensive guides.
