# Deployment Guide
## Complete Setup Instructions for Competitor Monitor Automation

**Last Updated:** June 2026  
**Version:** 1.0  
**Status:** Production Ready

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Step 1: Apify Account Setup](#step-1-apify-account-setup)
3. [Step 2: Claude API Setup](#step-2-claude-api-setup)
4. [Step 3: Slack Webhook Setup](#step-3-slack-webhook-setup)
5. [Step 4: Airtable Setup](#step-4-airtable-setup)
6. [Step 5: Make.com Scenario Setup](#step-5-makecom-scenario-setup)
7. [Step 6: Testing & Verification](#step-6-testing--verification)
8. [Step 7: Activation & Scheduling](#step-7-activation--scheduling)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

**Required accounts:**
- ✅ Apify account (https://apify.com)
- ✅ Anthropic Claude API access (https://console.anthropic.com)
- ✅ Make.com account (https://www.make.com)
- ✅ Slack workspace (https://slack.com)
- ✅ Airtable account (https://airtable.com)

**Required tools:**
- ✅ Web browser (Chrome, Firefox, Safari)
- ✅ Text editor (to save API keys)
- ✅ 30-45 minutes for complete setup

**Skills needed:**
- ✅ Basic account creation & navigation
- ✅ Copy/paste of API keys
- ✅ No coding required

---

## Step 1: Apify Account Setup

### 1.1 Create Apify Account

1. Go to **https://apify.com**
2. Click **"Sign up"** (top right)
3. Sign up with email or Google/GitHub
4. Verify email
5. Log in to dashboard

### 1.2 Get Apify API Key

1. Click your **profile icon** (top right)
2. Select **"Settings"** → **"Integrations"**
3. Find **"API tokens"** section
4. Click **"Create token"** or view existing token
5. Copy your **Personal API token** (starts with `apify_`)
6. **Save to safe location** (you'll need this in Make.com)

**Example token format:**
```
apify_...long_alphanumeric_string...
```

### 1.3 Create Apify Web Scraper Task

1. In Apify dashboard, click **"Explore"** (left sidebar)
2. Search for **"Web Scraper"** by Apify
3. Click on "Web Scraper" (the official Apify actor)
4. Click **"Try for free"** or **"Use"**
5. In the input form, add competitor URLs:
   ```
   https://asana.com/pricing
   https://monday.com/pricing
   https://notion.so/pricing
   https://linear.app/pricing
   ```
6. Set **"Wait for load time"** to `10000` (milliseconds)
7. Click **"Save as task"** (important!)
8. Name it: `competitor-monitor-task`
9. Copy the **Task ID** from URL (format: `G76wlAv3cuENttX7b`)
10. **Save Task ID** (you'll need this in Make.com)

**Where to find Task ID:**
- URL: `https://console.apify.com/actors/tasks/[TASK_ID_HERE]/input`
- The long code in the URL is your Task ID

### 1.4 Test Apify Task (Optional but Recommended)

1. Go back to your task
2. Click **"Start"** (blue button)
3. Wait 2-3 minutes
4. Click **"Results"** or **"Dataset"**
5. You should see HTML from all 4 competitor sites
6. **Verify:** Look for competitor names and pricing language

---

## Step 2: Claude API Setup

### 2.1 Create Anthropic Account

1. Go to **https://console.anthropic.com**
2. Click **"Sign up"**
3. Create account with email
4. Verify email
5. Log in

### 2.2 Set Up Billing

1. Go to **"Settings"** → **"Billing"**
2. Add payment method (credit/debit card)
3. Set usage limit (e.g., $10/month to be safe)
4. Save billing info

### 2.3 Get Claude API Key

1. In the console, click **"API Keys"** (left sidebar)
2. Click **"Create Key"**
3. Name it: `competitor-monitor`
4. Click **"Create"**
5. Copy the full key (starts with `sk-ant-`)
6. **Save to safe location** (never share this)

**Example key format:**
```
sk-ant-...very_long_alphanumeric_string...
```

### 2.4 Test Claude API (Optional)

You can test with a simple curl command if comfortable with terminal:
```bash
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: YOUR_KEY_HERE" \
  -H "Content-Type: application/json" \
  -d '{"model": "claude-opus-4-6", "max_tokens": 100, "messages": [{"role": "user", "content": "Say hello"}]}'
```

If successful, you'll get a JSON response with Claude's greeting.

---

## Step 3: Slack Webhook Setup

### 3.1 Create Slack Incoming Webhook

1. Go to your **Slack workspace**
2. Click **workspace name** (top left)
3. Select **"Settings & administration"** → **"Manage apps"**
4. Search for **"Incoming Webhooks"**
5. Click **"Incoming Webhooks"** app
6. Click **"Add to Slack"** (or "Install")
7. Choose channel: **`#competitive-intel`** (create if doesn't exist)
8. Click **"Add Incoming Webhooks Integration"**
9. Copy the **Webhook URL** (long URL starting with `https://hooks.slack.com/...`)
10. **Save to safe location**

**Example Webhook URL format:**
```
https://hooks.slack.com/services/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
```

### 3.2 Create Slack Channel (If Needed)

If `#competitive-intel` doesn't exist:
1. In Slack, click **"+"** next to "Channels"
2. Type: `competitive-intel`
3. Create channel
4. Add team members who should see briefings

---

## Step 4: Airtable Setup

### 4.1 Create Airtable Account

1. Go to **https://airtable.com**
2. Sign up with email or Google
3. Create workspace
4. Log in

### 4.2 Create Base

1. Click **"Create a new base"**
2. Name it: **`Competitor Monitor`**
3. Click **"Create"**

### 4.3 Create Table & Fields

1. Rename "Table 1" to **`Competitor Monitor`** (or create new table)
2. Delete the default "Name" field
3. Add these fields in order:

| Field Name | Type | Notes |
|---|---|---|
| Date | Date | Snapshot date |
| Competitor Name | Single line text | Company name |
| Pricing | Long text | Pricing structure |
| Features | Long text | Product features |
| Partnerships | Long text | Integrations/partnerships |
| Leadership Changes | Long text | Team updates |
| Key Metrics | Long text | Growth metrics |
| Website Title | Single line text | Page title |
| Source URL | URL | Origin URL |
| Data Confidence Score | Single line text | High/Medium/Low |
| Raw HTML | Long text | Page snapshot |

### 4.4 Get Airtable API Key

1. Click your **profile icon** (top right)
2. Select **"Account"** → **"API"**
3. Click **"Generate API key"** or copy existing token
4. Copy the **Personal access token** (starts with `pat_`)
5. **Save to safe location**

**Example token format:**
```
pat_...alphanumeric_string...
```

### 4.5 Get Base ID

1. Open your **"Competitor Monitor"** base
2. Look at the URL: `https://airtable.com/app/[BASE_ID_HERE]/...`
3. Copy the `[BASE_ID_HERE]` part
4. **Save it**

---

## Step 5: Make.com Scenario Setup

### 5.1 Create Make.com Account

1. Go to **https://www.make.com**
2. Click **"Sign up"**
3. Create account
4. Verify email
5. Log in

### 5.2 Create Scenario

1. Click **"Create a new scenario"**
2. Name it: **`Daily Competitor Monitor`**
3. Click **"Create"**

### 5.3 Build the Scenario (11 modules)

Follow the complete flow below. **Copy the exact names and configurations:**

#### Module 1: Schedule Daily 8AM

1. Click plus icon (blank canvas)
2. Search: **"Schedule"**
3. Select: **"Trigger"**
4. Settings:
   - Type: **Daily**
   - Time: **08:00** (8 AM)
   - Timezone: Your timezone
5. Click OK

#### Module 2: Apify Run Task Competitors

1. Click plus below Schedule
2. Search: **"Apify"**
3. Select: **"Call actor (get data)"** → Then choose **"Run a task"**
4. Click "Add" (create connection):
   - Paste your **Apify API Key**
   - Click "Save"
5. Settings:
   - Task: Paste your **Task ID** (from Step 1.3)
   - Run synchronously: **Yes**
6. Click OK
7. Add error handler: Click 3 dots → "Add error handler" → Slack (see Step 8)

#### Module 3: Apify Get Dataset HTML

1. Click plus below Apify Run Task
2. Search: **"Apify"**
3. Select: **"Get dataset items"**
4. Use same Apify connection
5. Settings:
   - Dataset: Select from Apify Run Task output
6. Click OK

#### Module 4: Airtable Search Yesterday Data

1. Click plus below Apify Get Dataset
2. Search: **"Airtable"**
3. Select: **"Search records"**
4. Click "Add" (create connection):
   - Paste your **Airtable API Key**
   - Click "Save"
5. Settings:
   - Base: Your "Competitor Monitor" base
   - Table: "Competitor Monitor"
   - Filter: `{Date} = DATEADD(TODAY(), -1, 'days')`
   - Sort: Date descending
   - Limit: 1
6. Click OK

#### Module 5: Text Aggregator Yesterday

1. Click plus below Airtable Search
2. Search: **"Text"**
3. Select: **"Compose"**
4. Settings:
   - Text field: Format Airtable output as readable text
   ```
   COMPETITOR: {{competitor_name}}
   PRICING: {{pricing}}
   FEATURES: {{features}}
   PARTNERSHIPS: {{partnerships}}
   KEY METRICS: {{key_metrics}}
   ```
5. Click OK

#### Module 6: Claude Briefing Analysis

1. Click plus below Text Aggregator
2. Search: **"Claude"**
3. Select: **"Anthropic Claude"**
4. Click "Add" (create connection):
   - Paste your **Claude API Key**
   - Click "Save"
5. Settings:
   - Model: **claude-opus-4-6**
   - Max Tokens: **1500**
   - Message 1 (System): Paste from [claude-prompts.md](./claude-prompts.md) — "Briefing Analysis Prompt"
   - Message 2 (User): Add yesterday's aggregated data + today's Apify data
6. Click OK
7. Add error handler: Click 3 dots → "Add error handler" → Slack

#### Module 7: Claude Data Structure JSON

1. Click plus below Claude Briefing
2. Search: **"Claude"**
3. Select: **"Anthropic Claude"**
4. Use same Claude connection
5. Settings:
   - Model: **claude-opus-4-6**
   - Max Tokens: **1500**
   - Message 1 (System): Paste from [claude-prompts.md](./claude-prompts.md) — "Data Structure Prompt"
   - Message 2 (User): Include Apify data output
6. Click OK
7. Add error handler: Click 3 dots → "Add error handler" → Slack

#### Module 8: JSON Parse Output

1. Click plus below Claude Data Structure
2. Search: **"JSON"**
3. Select: **"Parse JSON"**
4. Settings:
   - JSON String: Click dynamic icon → Claude Data Structure → text content
5. Click OK

#### Module 9: Iterator Loop Competitors

1. Click plus below JSON Parse
2. Search: **"Iterator"**
3. Click it
4. Settings:
   - Array: Click dynamic icon → JSON Parser → root
5. Click OK

#### Module 10: Slack Send Briefing

1. Click plus below Iterator (or in parallel from Claude Briefing)
2. Search: **"Slack"**
3. Select: **"Send a message"**
4. Click "Add" (create connection):
   - Connection type: **Slack (bot)**
   - Click "Authorize"
   - Follow Slack auth flow
5. Settings:
   - Channel: **#competitive-intel**
   - Message: Click dynamic icon → Claude Briefing → content → text
6. Click OK

#### Module 11: Airtable Create Records

1. Click plus below Iterator
2. Search: **"Airtable"**
3. Select: **"Create a record"**
4. Use same Airtable connection
5. Settings:
   - Base: "Competitor Monitor"
   - Table: "Competitor Monitor"
   - Map each field from Iterator:
     - Date → {{date}}
     - Competitor Name → {{competitor_name}}
     - Pricing → {{pricing}}
     - Features → {{features}}
     - Partnerships → {{partnerships}}
     - Leadership Changes → {{leadership_changes}}
     - Key Metrics → {{key_metrics}}
     - Website Title → {{website_title}}
     - Source URL → {{source_url}}
     - Data Confidence Score → {{data_confidence_score}}
     - Raw HTML → {{raw_html}}
6. Click OK
7. Add error handler: Click 3 dots → "Add error handler" → Slack

### 5.4 Add Error Handlers (4 total)

For each of these modules, add a Slack error handler:
1. Apify Run Task Competitors
2. Claude Briefing Analysis
3. Claude Data Structure JSON
4. Airtable Create Records

**For each error handler:**
- Click 3 dots on module
- Select "Add error handler"
- Choose "Send a message" (Slack)
- Use same Slack webhook
- Message template:
  ```
  ⚠️ [MODULE_NAME] FAILED
  Error: {{error.message}}
  Time: {{now}}
  Action: Check [relevant system] status
  ```

---

## Step 6: Testing & Verification

### 6.1 Test Complete Scenario

1. In Make.com, click **"Save"** (top left)
2. Click the **play icon** (Manual Run)
3. Wait 3-5 minutes for completion
4. Check **Execution history** (all modules green?)

### 6.2 Verify Slack Output

1. Go to your Slack workspace
2. Open **#competitive-intel** channel
3. You should see the daily briefing with:
   - Current pricing structure
   - Critical changes (if any)
   - New features
   - Partnerships
   - Strategic signals

### 6.3 Verify Airtable Output

1. Go to your Airtable **"Competitor Monitor"** table
2. You should see **3 new rows** (one per competitor):
   - Asana
   - Linear
   - monday.com
3. Verify all fields are populated
4. Check dates are correct

### 6.4 Verify Error Handlers

1. All error handlers should be silent (no alerts) if everything worked
2. No error messages in Make.com execution history

---

## Step 7: Activation & Scheduling

### 7.1 Activate the Scenario

1. In Make.com, find the scenario toggle (top right area)
2. Click to turn **ON** (should be blue)
3. Scenario is now active and will run at 8 AM daily

### 7.2 Verify Schedule Settings

1. Click on the **Schedule module**
2. Verify:
   - Type: **Daily**
   - Time: **08:00**
   - Timezone: **Correct for your location**
3. Click OK

### 7.3 First Automated Run

1. Leave scenario **ON**
2. Tomorrow at 8:00 AM, it will run automatically
3. Check Slack for briefing
4. Check Airtable for new records
5. No manual intervention needed!

---

## Troubleshooting

### "Apify task returns empty results"

**Solution:**
1. Go to Apify console
2. Run the task manually
3. Check "Results" tab
4. If empty, verify URLs are accessible
5. Increase wait time to 15000ms

### "Claude API returns 401 error"

**Solution:**
1. Verify API key is correct (copy from console again)
2. Check billing is set up (add payment method)
3. Recreate API key in Claude console
4. Update Make.com with new key

### "Airtable field validation error"

**Solution:**
1. Check "Data Confidence Score" field type is "Single line text" (not Number)
2. Verify all other field types match documentation
3. Re-run scenario

### "Slack webhook invalid"

**Solution:**
1. Create new Incoming Webhook in Slack
2. Copy new URL
3. Update Make.com Slack module connection
4. Test again

### "Only 1 record created instead of 3"

**Solution:**
1. Check Iterator is properly configured (Array → root)
2. Verify JSON Parser output shows 3 bundles
3. Check Airtable module processes all iterations
4. Re-run manually

---

## Quick Reference

### API Keys to Save

Save these in a secure location (password manager, encrypted file):

```
Apify API Key: apify_...
Apify Task ID: G76wlAv3cuENttX7b
Claude API Key: sk-ant-...
Slack Webhook: https://hooks.slack.com/services/...
Airtable API Key: pat_...
Airtable Base ID: app...
```

### URLs to Bookmark

- Apify Console: https://console.apify.com
- Claude Console: https://console.anthropic.com
- Make.com Scenario: https://www.make.com (find "Daily Competitor Monitor")
- Airtable Base: https://airtable.com (find "Competitor Monitor")
- Slack Channel: #competitive-intel in your workspace

### Daily Checklist

- [ ] Briefing arrives in Slack at ~8:00 AM
- [ ] Airtable has 3 new records
- [ ] No error alerts in Slack
- [ ] Data quality looks good

---

## Support

If you encounter issues not covered above, refer to:
- [Troubleshooting Guide](../Competitor_Monitor_Complete_Documentation.md#troubleshooting)
- Make.com execution history (shows detailed error messages)
- Apify console (test scraper independently)
- Claude API docs (test API independently)

---

**Setup complete! Your competitor monitoring automation is now live.** 🚀

Next: See `docs/claude-prompts.md` to optimize prompt quality.
