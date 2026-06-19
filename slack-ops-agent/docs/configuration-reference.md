# Configuration Reference

Complete guide to all environment variables, configuration options, and settings.

---

## Environment Variables

### Required Variables

These must be set or the bot will not start.

#### Slack Configuration

**SLACK_BOT_TOKEN**
- **Type:** String
- **Format:** `xoxb-...`
- **How to find:** Slack workspace → Settings → Install App → Bot User OAuth Token
- **Purpose:** Authenticates the bot to Slack
- **Example:** `SLACK_BOT_TOKEN=xoxb-123456789-9876543210-AbCdEfGhIjKlMnOpQrStUv`

**SLACK_APP_TOKEN**
- **Type:** String
- **Format:** `xapp-...`
- **How to find:** Slack workspace → App Management → Socket Mode → App-Level Token
- **Purpose:** Enables Socket Mode (persistent connection to Slack)
- **Example:** `SLACK_APP_TOKEN=xapp-1-A123456789-B987654321-AbCdEfGhIjKl`

**SLACK_SIGNING_SECRET**
- **Type:** String
- **How to find:** Slack workspace → Basic Information → Signing Secret
- **Purpose:** Verifies requests from Slack are authentic
- **Example:** `SLACK_SIGNING_SECRET=abcdef1234567890abcdef1234567890`

**SLACK_IT_CHANNEL_ID**
- **Type:** String
- **Format:** `C0XXXXXXXX`
- **How to find:** Slack → Right-click channel → View details → Scroll to ID
- **Purpose:** Primary IT support channel (optional, used for announcements)
- **Example:** `SLACK_IT_CHANNEL_ID=C0BAK3ZH0CE`

**SLACK_ONCALL_CHANNEL_ID**
- **Type:** String
- **Format:** `C0XXXXXXXX`
- **How to find:** Slack → Right-click channel → View details → Scroll to ID
- **Purpose:** On-call team receives escalation alerts here (RESTRICTED ACCESS)
- **Example:** `SLACK_ONCALL_CHANNEL_ID=C0BAK3ZH1AB`

**SLACK_AUDIT_CHANNEL_ID**
- **Type:** String
- **Format:** `C0XXXXXXXX`
- **How to find:** Slack → Right-click channel → View details → Scroll to ID
- **Purpose:** Security/compliance audit logs (RESTRICTED ACCESS)
- **Example:** `SLACK_AUDIT_CHANNEL_ID=C0BAK3ZH2CD`

#### Anthropic (Claude) Configuration

**ANTHROPIC_API_KEY**
- **Type:** String
- **Format:** `sk-ant-...`
- **How to find:** [console.anthropic.com](https://console.anthropic.com) → API Keys → Create Key
- **Purpose:** Authenticates requests to Claude API
- **Pricing:** ~$0.01-0.05 per message (varies by model)
- **Example:** `ANTHROPIC_API_KEY=sk-ant-1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p`
- **Model used:** Claude Opus 4.5 (most capable, best for complex reasoning)

**ANTHROPIC_MODEL** (Optional)
- **Type:** String
- **Default:** `claude-opus-4-5`
- **Options:** 
  - `claude-opus-4-5` — Most capable (recommended)
  - `claude-sonnet-4-6` — Faster, cheaper
  - `claude-haiku-4-5` — Fastest, cheapest
- **Purpose:** Choose Claude model to use
- **Example:** `ANTHROPIC_MODEL=claude-opus-4-5`

#### Pinecone Configuration

**PINECONE_API_KEY**
- **Type:** String
- **How to find:** [app.pinecone.io](https://app.pinecone.io) → API Keys
- **Purpose:** Authenticates requests to Pinecone vector database
- **Pricing:** Free tier: 1 index, 100K vectors; $0.04/1K vectors after
- **Example:** `PINECONE_API_KEY=d1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p`

**PINECONE_INDEX_NAME** (Optional)
- **Type:** String
- **Default:** `opsbot-documents`
- **Purpose:** Name of the Pinecone index to store vectors in
- **Example:** `PINECONE_INDEX_NAME=opsbot-documents`

#### OpenAI Configuration (for embeddings)

**OPENAI_API_KEY**
- **Type:** String
- **Format:** `sk-...`
- **How to find:** [platform.openai.com](https://platform.openai.com) → API Keys
- **Purpose:** Generate embeddings for documents and queries
- **Model:** `text-embedding-3-small` (recommended, cheap & fast)
- **Pricing:** $0.02 per 1M tokens (~$0.000002 per embedding)
- **Example:** `OPENAI_API_KEY=sk-proj-abc123def456ghi789jkl012mno345pqr`

#### Jira Configuration

**JIRA_URL**
- **Type:** String
- **Format:** `https://yourcompany.atlassian.net` (base URL only, no trailing slash)
- **How to find:** Jira login page URL
- **Purpose:** Base URL for Jira instance
- **⚠️ IMPORTANT:** Must be base URL only (no `/rest/api` or paths)
- **Example:** `JIRA_URL=https://angelpelausa.atlassian.net`

**JIRA_EMAIL**
- **Type:** String
- **How to find:** Email of account that created the API token
- **Purpose:** Authenticates to Jira API
- **⚠️ IMPORTANT:** Must match the email that created the token exactly
- **Example:** `JIRA_EMAIL=angel.pelausa@gmail.com`

**JIRA_API_TOKEN**
- **Type:** String
- **How to find:** Jira → Profile → Security → API Tokens → Create Token
- **Purpose:** API authentication for Jira
- **Expires:** Tokens last 1 year, refresh annually
- **Example:** `JIRA_API_TOKEN=ATATT3xFfG123H456I789J012K345L67890MNO`

**JIRA_PROJECT_KEY**
- **Type:** String
- **Format:** 2-10 uppercase letters (e.g., `KAN`, `ITOPS`, `IT`)
- **How to find:** Jira → Project settings → Project Key
- **Purpose:** Which Jira project to create tickets in
- **⚠️ IMPORTANT:** Must match your actual project key
- **Example:** `JIRA_PROJECT_KEY=KAN`

**JIRA_ONCALL_ASSIGNEE** (Optional)
- **Type:** String
- **Format:** Jira account ID (e.g., `712020:fb0c9229-625c-4e61-a95c-dee67062faa3`)
- **How to find:** Jira → Profile → View profile → Account ID (at top)
- **Purpose:** Default assignee for escalation tickets
- **If empty:** Tickets assigned to project default
- **Example:** `JIRA_ONCALL_ASSIGNEE=712020:fb0c9229-625c-4e61-a95c-dee67062faa3`

#### Security Configuration

**SECRET_KEY**
- **Type:** String
- **Format:** 32+ random characters
- **How to generate:** `python -c "import secrets; print(secrets.token_hex(32))"`
- **Purpose:** Encryption key for sensitive data
- **⚠️ IMPORTANT:** Generate once, store safely, never share
- **Example:** `SECRET_KEY=a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0`

---

### Optional Variables

These can be left blank without breaking the bot.

#### Password Reset API (Optional)

**AUTH_API_BASE_URL**
- **Type:** String
- **Example:** `https://auth-api.company.com`
- **Purpose:** Backend API for password resets
- **If blank:** Bot escalates password reset requests instead

**AUTH_API_KEY**
- **Type:** String
- **Purpose:** API key for authentication to password reset API
- **If blank:** Password resets will not be attempted

**AUTH_API_SECRET**
- **Type:** String
- **Purpose:** Secret key for password reset API
- **If blank:** Password resets will not be attempted

#### Knowledge Base

**LOCAL_KNOWLEDGE_BASE_PATH** (Optional)
- **Type:** String
- **Default:** `knowledge_base`
- **Purpose:** Folder where local markdown documents are stored
- **Example:** `LOCAL_KNOWLEDGE_BASE_PATH=./knowledge_base`

#### Logging

**LOG_LEVEL** (Optional)
- **Type:** String
- **Default:** `INFO`
- **Options:** `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`
- **Purpose:** Verbosity of logging output
- **Recommended:** `INFO` for production, `DEBUG` for troubleshooting
- **Example:** `LOG_LEVEL=INFO`

**LOG_FILE** (Optional)
- **Type:** String
- **Default:** `logs/app.log`
- **Purpose:** Where to save log files
- **Example:** `LOG_FILE=logs/app.log`

---

## Configuration by Environment

### Development (.env.example)

```dotenv
# Slack (test workspace)
SLACK_BOT_TOKEN=xoxb-dev-token
SLACK_APP_TOKEN=xapp-dev-token
SLACK_SIGNING_SECRET=dev-secret

# Channels
SLACK_IT_CHANNEL_ID=C0DEVTEST1
SLACK_ONCALL_CHANNEL_ID=C0DEVTEST2
SLACK_AUDIT_CHANNEL_ID=C0DEVTEST3

# APIs (test keys)
ANTHROPIC_API_KEY=sk-ant-dev-key
PINECONE_API_KEY=dev-pinecone-key
OPENAI_API_KEY=sk-dev-key

# Jira (dev instance)
JIRA_URL=https://dev-company.atlassian.net
JIRA_EMAIL=dev@company.com
JIRA_API_TOKEN=dev-token-123

# Security
SECRET_KEY=dev-secret-key-32-chars-minimum

# Logging
LOG_LEVEL=DEBUG
```

### Production (Render)

Same as development, but with:
- Production Slack workspace tokens
- Production Jira instance
- Production Anthropic/Pinecone keys
- Stronger SECRET_KEY (32+ random chars)
- LOG_LEVEL=INFO (less verbose)

---

## Bot Behavior Configuration

These settings are in code but can be customized.

### Escalation Thresholds

**Location:** `config.py`

```python
MAX_RETRIES_BEFORE_ESCALATION = 3          # Escalate after 3 failed tool attempts
FRUSTRATION_THRESHOLD = 0.7                # Escalate if frustration_score > 0.7
RATE_LIMIT_PER_MINUTE = 10                 # Max messages per user per minute
```

### Auto-Escalation Keywords

**Location:** `agents/escalation_agent.py`

```python
AUTO_ESCALATE_KEYWORDS = {
    "breach", "hacked", "ransomware", "phishing", 
    "malware", "compromised", "data leak", "unauthorized access",
    "suspicious", "attack", "security incident"
}
```

Triggers INSTANT escalation to on-call team.

### Never Auto-Execute Actions

**Location:** `agents/function_caller.py`

```python
ALWAYS_ESCALATE_ACTIONS = {
    "delete_user_account",
    "modify_billing",
    "access_audit_logs",
    "change_security_policy",
    "mass_email"
}
```

These always require human approval.

### Conversation Memory

**Location:** `slack_handlers/message_handler.py`

```python
MAX_HISTORY_MESSAGES = 20  # Keep last 20 messages in memory per user
```

---

## API Rate Limits

### Slack Bolt

- **Message handling:** Unlimited
- **API calls:** 3000/hour per workspace

### Anthropic (Claude)

- **Requests:** 1,000/day (free tier); higher on paid
- **Tokens:** Usage-based pricing
- **Model:** Claude Opus 4.5 - $15/1M input tokens, $75/1M output tokens

### Pinecone

- **Free tier:** 100K vectors
- **Queries:** Unlimited
- **Upserts:** Unlimited
- **Pricing:** $0.04/1K vectors after free tier

### OpenAI (Embeddings)

- **Text-embedding-3-small:** $0.02/1M tokens
- **Average:** ~20-100 tokens per document chunk

### Jira

- **API calls:** 1000/hour per user
- **Botting detection:** 10K/minute (for all bots)

---

## Verification Checklist

Before deploying, verify all variables:

```bash
# Check all required variables are set
python -c "from config import settings; print('✓ All required settings valid')"

# Run health check
python scripts/health_check.py

# Should see:
# [PASS] Anthropic API
# [PASS] Pinecone Index
# [PASS] Slack Workspace
# [PASS] Jira Integration
# [PASS] OpenAI Embeddings
```

---

## Troubleshooting Configuration

### Bot won't start

**Check error message:**
```bash
python main.py
# Look for: "missing required environment variable"
```

**Fix:** Add missing variable to `.env` and restart.

### "invalid API key"

**Check:**
- API key is correct (not copy-pasted wrong)
- API key hasn't expired
- API key has necessary permissions

**Fix:**
1. Regenerate new API key
2. Update `.env`
3. Restart bot

### "The target project doesn't exist"

**Issue:** `JIRA_PROJECT_KEY` doesn't match Jira project

**Fix:**
1. Go to Jira project settings
2. Copy exact project key
3. Update `.env` with correct key
4. Restart bot

### "Please select a valid user"

**Issue:** `JIRA_ONCALL_ASSIGNEE` is invalid or user doesn't exist

**Fix:**
1. Either leave `JIRA_ONCALL_ASSIGNEE` blank (use project default)
2. Or find correct Jira account ID and update

---

## Advanced Configuration

### Using Environment File

Instead of `.env`, set variables in shell:

```bash
# Bash/Zsh
export SLACK_BOT_TOKEN=xoxb-...
export SLACK_APP_TOKEN=xapp-...
python main.py

# PowerShell
$env:SLACK_BOT_TOKEN="xoxb-..."
$env:SLACK_APP_TOKEN="xapp-..."
python main.py
```

### Using Render Environment Variables

1. Render dashboard → Service → Environment
2. Add variables one by one
3. No need for `.env` file in code (except `.env.example`)

### Using Docker Secrets (Advanced)

For enterprise deployments with sensitive data:

```dockerfile
# Dockerfile
RUN --mount=type=secret,id=slack_token \
    export SLACK_BOT_TOKEN=$(cat /run/secrets/slack_token)
```

---

## Security Best Practices

1. **Never commit `.env` to GitHub**
   - Use `.env.example` with placeholder values only
   - Git will ignore `.env` if `.gitignore` includes it

2. **Rotate tokens quarterly**
   - Jira API tokens
   - OpenAI API keys
   - Anthropic API keys

3. **Use strong SECRET_KEY**
   - 32+ random characters
   - Never reuse across projects
   - Store securely in password manager

4. **Restrict channel access**
   - `#oncall-alerts` — Only on-call team
   - `#audit-log` — Only IT/Security

5. **Monitor API usage**
   - Check Anthropic usage dashboard
   - Check Pinecone vector count
   - Alert if usage spikes

---

## Configuration Validation

All configuration is validated at startup using Pydantic:

```python
# config.py validates:
- All required fields are present
- Types are correct (string, int, etc.)
- Jira URL format is valid
- API keys are provided
- Email format is valid
```

If validation fails, bot exits with clear error message.

---

## Next Steps

1. ✅ Copy `.env.example` to `.env`
2. ✅ Fill in all required variables
3. ✅ Run health check: `python scripts/health_check.py`
4. ✅ Start bot: `python main.py`
5. ✅ Test in Slack: Ask a question

For deployment, see `deployment.md`.
