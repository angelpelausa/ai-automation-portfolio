# Deployment Guide

This document covers three deployment options: local development, Docker containers, and Render.com for 24/7 production hosting.

---

## Option 1: Local Development

### Quick Start

```bash
# Activate virtual environment
# Windows PowerShell:
. venv\Scripts\Activate.ps1

# Windows Git Bash:
source venv/Scripts/activate

# Mac/Linux:
source venv/bin/activate

# Run the bot
python main.py
```

**Output:**
```
[info] Slack Ops Agent initialized
[info] Socket Mode connected
[info] Health check passed
[info] Ready to receive messages
```

### When to Use

- ✅ Development and testing
- ✅ Debugging issues locally
- ✅ Testing new prompts/documents
- ❌ Production (bot stops when terminal closes)

### Limitations

- Bot only runs while terminal is open
- Crashes restart manually
- No automatic backups
- Single machine only

---

## Option 2: Docker (Local Container)

### Prerequisites

- Docker Desktop installed
- All environment variables in `.env`

### Deploy with Docker Compose

```bash
# Start the bot in a container
docker-compose up

# Or run in background
docker-compose up -d

# View logs
docker-compose logs -f slack-ops-agent

# Stop the bot
docker-compose down
```

### Docker Compose Configuration

The included `docker-compose.yml` includes:

```yaml
services:
  slack-ops-agent:
    build: .
    container_name: slack-ops-agent
    env_file: .env
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped
    volumes:
      - ./knowledge_base:/app/knowledge_base  # Mount local docs
```

### What This Does

- ✅ Runs bot in isolated container
- ✅ Automatic restart on crash
- ✅ Easy to stop/start
- ✅ Volumes mount local docs
- ❌ Still local machine only

### When to Use

- ✅ Testing Docker deployment
- ✅ Ensuring consistency across machines
- ✅ Local demos
- ❌ Production (need cloud hosting)

### Troubleshooting Docker

**Container won't start:**
```bash
docker-compose logs slack-ops-agent
```

**Check if running:**
```bash
docker ps
```

**Rebuild image:**
```bash
docker-compose build --no-cache
docker-compose up
```

---

## Option 3: Render.com (Production 24/7)

### Why Render.com?

- ✅ 99.9% uptime SLA
- ✅ Automatic SSL certificates
- ✅ GitHub integration (auto-deploy on push)
- ✅ Easy environment variable management
- ✅ Free to start, scales as you grow
- ✅ $7-25/month for hobby tier

### Step 1: Prepare GitHub Repository

```bash
# Initialize git (if not done)
git init
git add .
git commit -m "Initial commit: Slack Ops Agent"

# Create repo on github.com and push
git branch -M main
git remote add origin https://github.com/yourusername/slack-ops-agent.git
git push -u origin main
```

### Step 2: Create Render Account

1. Go to [render.com](https://render.com)
2. Click "Sign up"
3. Connect your GitHub account
4. Authorize Render to access your repos

### Step 3: Deploy to Render

1. **Create new Web Service**
   - Dashboard → "New +" → "Web Service"

2. **Connect GitHub repo**
   - Search for `slack-ops-agent`
   - Select your repository
   - Click "Connect"

3. **Configure deployment**
   - **Name:** `slack-ops-agent` (or your choice)
   - **Environment:** `Docker`
   - **Region:** Choose closest to you (e.g., Singapore for Philippines)
   - **Pricing Plan:** `Starter` ($7/month, includes 0.5 CPU)

4. **Set environment variables**
   - Click "Environment"
   - Add all variables from `.env`:
     ```
     SLACK_BOT_TOKEN=xoxb-...
     SLACK_APP_TOKEN=xapp-...
     ANTHROPIC_API_KEY=sk-ant-...
     PINECONE_API_KEY=...
     JIRA_EMAIL=angel.pelausa@gmail.com
     ... (all others)
     ```

5. **Deploy**
   - Click "Create Web Service"
   - Render builds Docker image
   - Deploys automatically
   - Takes 3-5 minutes

### Step 4: Verify Deployment

```bash
# Check deployment status
# View in Render dashboard → "Logs" tab

# Expected output:
[info] Slack Ops Agent initialized
[info] Socket Mode connected
[info] Health check passed
```

### Step 5: Set Up Auto-Deploy

Once deployed, every push to GitHub auto-deploys:

```bash
# Make a change locally
nano README.md
git add .
git commit -m "Update docs"
git push origin main

# Render automatically redeploys within 30 seconds
# Check Dashboard → Deploys tab for status
```

### Render.com Configuration Reference

| Setting | Value |
|---|---|
| **Build Command** | Automatic (from Dockerfile) |
| **Start Command** | Automatic (from Dockerfile) |
| **Environment** | Docker |
| **Region** | Choose closest to users |
| **Auto-deploy** | Yes (on GitHub push) |
| **Health checks** | Automatic |
| **Restart policy** | Always restart on crash |

### Monitoring on Render

**Logs:**
- Dashboard → Service → "Logs" tab
- Real-time streaming
- Search and filter

**Metrics:**
- CPU usage
- Memory usage
- Request count
- Response time

**Alerts:**
- Set up email alerts for crashes
- Dashboard → Settings → Notifications

### Cost Breakdown (Monthly)

| Component | Free Tier | Starter ($7) |
|---|---|---|
| **Render Service** | $0 (max 750 hrs/month) | $7 (unlimited hours) |
| **Slack Bolt** | Free | Free |
| **Anthropic API** | Pay-per-use ($0.01-0.05/call) | Same |
| **Pinecone** | Free (1 index, 100K vectors) | Same |
| **OpenAI Embeddings** | Pay-per-use ($0.02/1M tokens) | Same |
| **Jira Cloud** | Free | Free |
| **Total** | $5-20/month | $12-25/month |

### Managing Secrets on Render

**Best Practices:**
1. Never commit `.env` to GitHub
2. Store all secrets in Render dashboard only
3. Rotate tokens quarterly
4. Use `.env.example` for documentation

**Update a secret:**
1. Dashboard → Environment
2. Edit the variable
3. Click "Save"
4. Service automatically redeploys

---

## Deployment Comparison

| Feature | Local | Docker | Render |
|---|---|---|---|
| **Uptime** | Manual | 99% | 99.9% |
| **Cost** | Free | Free | $7-25/mo |
| **Setup Time** | 5 min | 10 min | 15 min |
| **Auto-restart** | ❌ | ✅ | ✅ |
| **Auto-deploy** | ❌ | ❌ | ✅ |
| **Scalability** | Single machine | Single machine | Auto-scale |
| **Best For** | Development | Testing | Production |

---

## Monitoring in Production

### Health Checks

Render performs automatic health checks every 30 seconds. If bot crashes, it auto-restarts.

### Manual Health Check

```bash
# SSH into Render instance (optional)
# Or check logs: Dashboard → Logs

# Look for:
[info] Socket Mode connected
[info] Health check passed
```

### Common Production Issues

| Issue | Solution |
|---|---|
| Service crashes repeatedly | Check logs for errors, verify all env vars set |
| Memory usage high | Increase plan or optimize code |
| Slow responses | Check Anthropic/Pinecone latency |
| Bot offline | Check Render dashboard status |

### Logs to Monitor

**Critical logs (action needed):**
```
[error] Max retries exceeded
[error] Failed to create Jira ticket
[error] Socket Mode disconnected
```

**Info logs (normal operation):**
```
[info] Message received
[info] RAG results found
[info] Tool call detected
```

---

## Rollback & Recovery

### Rollback to Previous Version

If a deployment breaks the bot:

1. **Via GitHub:**
   ```bash
   git revert HEAD~1
   git push origin main
   # Render auto-deploys the previous version
   ```

2. **Via Render Dashboard:**
   - Deployments tab
   - Find working deployment
   - Click "Re-deploy"

### Backup & Restore

**Knowledge Base:**
```bash
# Backup local docs
cp -r knowledge_base knowledge_base.backup

# Restore if needed
cp -r knowledge_base.backup knowledge_base
python scripts/sync_documents.py
```

**Pinecone Vectors:**
- Automatic — not lost on redeploy
- Backed up by Pinecone
- Can recreate by running sync_documents.py

---

## Performance Tuning

### Response Time Targets

| Operation | Target | Current |
|---|---|---|
| RAG search | <500ms | 200-500ms |
| Claude API call | <3s | 1-3s |
| Jira ticket creation | <2s | 1-2s |
| **Total** | **<5s** | **2-5s** |

### Optimize on Render

**Increase CPU:**
```
Current: Starter ($7) with 0.5 CPU
Upgrade to: Standard ($25) with 2 CPU
```

**Increase Memory:**
```
Current: 512MB
Upgrade to: 1GB on Standard plan
```

### Monitor Performance

1. Dashboard → Metrics tab
2. Check CPU usage during peak hours
3. If consistently >80%, upgrade plan

---

## Security in Production

### Render Security Best Practices

1. **Environment Variables**
   - Store all secrets in Render, not code
   - Rotate API tokens quarterly
   - Use `.env.example` for docs only

2. **GitHub**
   - Keep repository private
   - Require PR reviews before merge
   - Use branch protection rules

3. **SSL/TLS**
   - Automatic on Render
   - All data encrypted in transit

4. **Firewall**
   - Render handles DDoS protection
   - Slack integration uses secure webhooks

### Audit Logs

Monitor these channels in Slack:
- `#audit-log` — Security events
- `#oncall-alerts` — Escalations
- Render logs — Service health

---

## Troubleshooting Deployment

### Bot not connecting to Slack

**Check:**
1. `SLACK_BOT_TOKEN` correct in Render environment
2. `SLACK_APP_TOKEN` correct
3. Logs show "Socket Mode connected"

**Fix:**
```bash
# Redeploy with new tokens
# Dashboard → Trigger deploy
```

### Jira tickets not creating

**Check logs:**
```
[error] Failed to create Jira ticket error=JiraError HTTP 400
```

**Verify in Render environment:**
- `JIRA_URL=https://company.atlassian.net` (base URL only)
- `JIRA_EMAIL=user@company.com` (exact email)
- `JIRA_API_TOKEN=valid-token` (not expired)
- `JIRA_PROJECT_KEY=KAN` (correct key)

**Fix:**
1. Update environment variable in Render
2. Click "Save"
3. Service auto-redeploys

### High latency

**Check Render metrics:**
- CPU usage >80%? Upgrade plan
- Memory usage >90%? Increase memory
- Check Anthropic API status

---

## Scaling for Growth

### Current Capacity (Starter Plan)

- **Concurrent users:** 50-100
- **Requests/min:** 30-50
- **Response time:** 2-5s

### When to Scale Up

| Metric | Threshold | Action |
|---|---|---|
| CPU usage | Consistent >80% | Upgrade to Standard ($25) |
| Memory usage | >90% | Increase memory |
| Response time | >10s | Check Anthropic/Pinecone latency |
| Concurrent users | >200 | Consider load balancing |

### Advanced Scaling (Enterprise)

For 500+ users:
- Multiple Render instances with load balancer
- Redis for distributed state
- PostgreSQL for persistence
- Message queue (RabbitMQ) for async processing

Contact Render support for enterprise options.

---

## Support & Next Steps

**Now:**
- ✅ Bot is deployed and running
- ✅ Monitoring active on Render
- ✅ Auto-deploy from GitHub working

**Next:**
1. Add more documents to knowledge_base/
2. Test escalation workflow
3. Monitor response times
4. Gather user feedback
5. Tune escalation thresholds based on usage

**Questions?**
- Check logs: Render dashboard → Logs tab
- Review configuration: See `configuration-reference.md`
- Troubleshoot issues: See `troubleshooting.md`
