# DEPLOYMENT GUIDE

Complete setup instructions for AI Inbox OS v2.0

---

## TABLE OF CONTENTS

1. Prerequisites
2. Step 1: Gmail Setup
3. Step 2: Airtable Setup
4. Step 3: Claude API Setup
5. Step 4: Telegram Bot Setup
6. Step 5: Make.com Configuration
7. Step 6: Scenario Deployment
8. Verification Checklist

---

## PREREQUISITES

**Before starting, you need:**
- Gmail account (with API access)
- Airtable account (free tier OK)
- Anthropic Claude API key
- Telegram account
- Make.com account (free tier OK)

**Estimated setup time:** 2-3 hours

---

## STEP 1: GMAIL SETUP

### 1.1 Enable Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project (or select existing)
3. Enable the Gmail API
   - Click "Enable APIs and Services"
   - Search for "Gmail API"
   - Click Enable
4. Create OAuth 2.0 credentials
   - Go to "Credentials"
   - Click "Create Credentials" → "OAuth 2.0 Client ID"
   - Application type: "Web application"
   - Add authorized redirect URI: `https://www.make.com/oauth/cb/google`
   - Download the credentials JSON file (save for later)

### 1.2 Create Gmail Labels

1. Open Gmail
2. Go to Settings → Labels
3. Create these labels:
   ```
   ACTION_CORE_Leads
   ACTION_CORE_Needs_Action
   ACTION_CORE_Follow_Up
   ACTION_CORE_Awaiting_Response
   ACTION_CORE_Delegated
   INFO_Read_Only
   INFO_References
   INFO_Receipts
   INFO_Subscriptions
   INFO_Spam
   ```

### 1.3 Get Gmail Connection Ready

Keep your Gmail credentials ready for Make.com (Step 5).

---

## STEP 2: AIRTABLE SETUP

### 2.1 Create Base

1. Go to [Airtable](https://airtable.com)
2. Create new base: **"AI Inbox OS"**

### 2.2 Create Tables

Create 4 tables with these fields:

#### Table 1: EMAILS (16 fields)

| Field Name | Type | Notes |
|---|---|---|
| Sender Email | Email | |
| Sender Name | Single line text | |
| Subject | Single line text | |
| Email Body | Long text | |
| Thread ID | Single line text | |
| Thread Summary | Long text | |
| Has Attachment | Checkbox | |
| Attachment Type | Single select: Contract, Invoice, Document, Other | |
| Extracted Amount | Number | |
| AI Category | Single select: Leads, Needs Action, Follow Up, Awaiting Response, Delegated, Read Only, References, Receipts, Subscriptions, Spam | |
| Urgency | Single select: Low, Medium, High | |
| Summary | Long text | |
| Reply Needed | Checkbox | |
| Draft Reply | Long text | |
| AI Sentiment | Single select: Positive, Neutral, Negative | |
| Status | Single select: New, In Progress, Done, Archived | |
| Timestamp | Date/time | |

#### Table 2: CONTACTS (4 fields)

| Field Name | Type | Notes |
|---|---|---|
| Email Address | Email | Primary key |
| Name | Single line text | |
| Relationship Stage | Single select: Lead, Client, Inactive, Partner | |
| Last Interaction Date | Date | |

#### Table 3: DAILY METRICS (10 fields)

| Field Name | Type | Notes |
|---|---|---|
| Date | Date | |
| Total Emails | Number | |
| Leads Count | Number | |
| Needs Action Count | Number | |
| Follow-ups Count | Number | |
| Awaiting Response Count | Number | |
| Attachments Processed | Number | |
| Threads Active | Number | |
| Emails Cleaned | Number | |
| Contacts Flagged for Outreach | Number | |

#### Table 4: FAILED EMAILS (7 fields)

| Field Name | Type | Notes |
|---|---|---|
| Email ID | Single line text | |
| Sender Email | Email | |
| Subject | Single line text | |
| Error Type | Single select: Claude Failed, Airtable Failed, Label Failed | |
| Error Message | Long text | |
| Timestamp | Date/time | |
| Status | Single select: New, Reviewed, Resolved | |

### 2.3 Get Airtable API Key

1. Go to [Airtable Account Settings](https://airtable.com/account)
2. In "API" section, generate a Personal Access Token
3. **Save this** - you'll need it for Make.com

**Note Base ID:**
- Go to your AI Inbox OS base
- Share button → Copy base link
- Base ID is the long string in the URL: `airtable.com/app/{BASE_ID}/`

---

## STEP 3: CLAUDE API SETUP

### 3.1 Get API Key

1. Go to [Anthropic Console](https://console.anthropic.com)
2. Go to "API Keys"
3. Create a new API key
4. **Save this** - you'll need it for Make.com

**Copy your API key exactly - you won't see it again!**

### 3.2 Set Usage Limits (Optional)

1. In API settings, set monthly spending limit ($10-20 recommended)
2. This prevents runaway charges if something goes wrong

---

## STEP 4: TELEGRAM BOT SETUP

### 4.1 Create Bot with BotFather

1. Open Telegram
2. Search for **@BotFather**
3. Send `/newbot`
4. Follow prompts:
   - Bot name: **TashBot** (or your choice)
   - Username: **TashBot_yourname** (must be unique)
5. **Copy the bot token** - looks like: `123456:ABC-DEF...`

### 4.2 Get Your Chat ID

1. Message your new TashBot (just say "hi")
2. Run this command in terminal:
   ```bash
   curl https://api.telegram.org/bot{YOUR_BOT_TOKEN}/getUpdates
   ```
   Replace `{YOUR_BOT_TOKEN}` with your actual token
3. Look for `"chat":{"id":XXXXXX}`
   - This number is your Chat ID
   - **Save this**

---

## STEP 5: MAKE.COM CONFIGURATION

### 5.1 Create Make.com Account

1. Go to [Make.com](https://make.com)
2. Sign up / Log in
3. Create team if needed

### 5.2 Add Connections

Make.com requires you to authenticate each service.

#### Gmail Connection

1. In Make.com, create new scenario
2. Add Gmail module
3. Click "Create a connection"
4. Authenticate with your Google account
5. Approve OAuth permissions

#### Claude Connection

1. Add Claude module to scenario
2. Click "Create a connection"
3. Paste your **Claude API Key** (from Step 3.1)
4. Save

#### Airtable Connection

1. Add Airtable module to scenario
2. Click "Create a connection"
3. Paste your **Airtable API Key** (from Step 2.3)
4. Save

#### Telegram Connection

1. Add Telegram module to scenario
2. Click "Create a connection"
3. Paste your **Telegram Bot Token** (from Step 4.1)
4. Save

---

## STEP 6: SCENARIO DEPLOYMENT

### 6.1 Deploy Scenario 1: Real-Time Email Processing

1. Create new scenario: "AI Inbox - Real-Time Email Processing"
2. Follow module setup in `/docs/SCENARIO_1.md`
3. Test with a sample email
4. Enable schedule (every 5 minutes)

### 6.2 Deploy Scenario 2: Daily Executive Briefing

1. Create new scenario: "AI Inbox - Daily Executive Briefing"
2. Follow module setup in `/docs/SCENARIO_2.md`
3. Test with manual run
4. Enable schedule (8:00 AM daily, your timezone)

### 6.3 Deploy Scenario 3: Smart Inbox Cleanup

1. Create new scenario: "AI Inbox - Smart Inbox Cleanup"
2. Follow module setup in `/docs/SCENARIO_3.md`
3. Test with manual run
4. Enable schedule (2:00 AM daily, your timezone)

---

## STEP 7: VERIFICATION CHECKLIST

### Gmail
- [ ] Gmail API enabled in Cloud Console
- [ ] OAuth credentials created
- [ ] Gmail labels created (10 total)
- [ ] Gmail connection working in Make.com

### Airtable
- [ ] Base "AI Inbox OS" created
- [ ] 4 tables created with all fields
- [ ] API key generated
- [ ] Airtable connection working in Make.com

### Claude
- [ ] API key obtained
- [ ] Spending limit set (optional but recommended)
- [ ] Claude connection working in Make.com

### Telegram
- [ ] TashBot created with BotFather
- [ ] Chat ID obtained
- [ ] Telegram connection working in Make.com

### Make.com
- [ ] All 3 scenarios created
- [ ] All connections tested
- [ ] Scenarios enabled and scheduled
- [ ] Test run successful (check Airtable for records)

---

## TROUBLESHOOTING

### Gmail API not connecting

**Problem:** "Authentication failed" when adding Gmail module

**Solution:**
1. Go to Google Cloud Console
2. Check OAuth consent screen is configured
3. Add your email as test user
4. Re-authenticate in Make.com

### Airtable connection fails

**Problem:** "Invalid API key"

**Solution:**
1. Verify API key is correct (no extra spaces)
2. Check API key hasn't expired
3. Generate new key if needed
4. Paste exactly into Make.com

### Claude API errors

**Problem:** "Invalid model" or "Authentication failed"

**Solution:**
1. Verify API key is correct
2. Check you're using correct model: `claude-3-5-sonnet-20241022`
3. Verify spending limit not exceeded
4. Check Claude status page for outages

### Telegram alerts not arriving

**Problem:** No Telegram messages received

**Solution:**
1. Verify Chat ID is correct: `curl` getUpdates again
2. Check bot token is correct
3. Verify Telegram connection in Make.com
4. Message bot manually to confirm it's working

### Scenario runs but no data in Airtable

**Problem:** Make.com runs successfully but Airtable stays empty

**Solution:**
1. Check Airtable connection in Make.com
2. Verify Base ID is correct
3. Check table names match exactly (case-sensitive)
4. Verify field names match (check for typos)
5. Check error handlers for Airtable errors

---

## NEXT STEPS

1. Complete all steps above
2. Run Scenario 1 with a test email
3. Check Airtable for records
4. Run Scenario 2 manually to get briefing
5. Check TashBot for Telegram messages
6. Enable schedules when confident everything works

---

## SUPPORT

**If something goes wrong:**
1. Check Make.com logs (History tab)
2. Check error handlers sent Telegram alerts
3. Review troubleshooting section above
4. Check API service status pages:
   - Gmail: https://www.google.com/appsstatus
   - Airtable: https://status.airtable.com
   - Anthropic: https://status.anthropic.com

**Common issues are usually:**
- Wrong API key (copy-paste carefully)
- Field names don't match in Airtable
- Gmail labels don't exist yet
- Spending limits exceeded

Good luck! 🚀
