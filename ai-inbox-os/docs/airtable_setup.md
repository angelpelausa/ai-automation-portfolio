# AIRTABLE SETUP GUIDE

Detailed Airtable table structure for AI Inbox OS v2.0

---

## QUICK START

1. Create base: **"AI Inbox OS"**
2. Create 4 tables (see below)
3. Configure fields exactly as shown
4. Get API key from Account Settings
5. Copy Base ID from URL

---

## TABLE 1: EMAILS

**Purpose:** Store all processed emails with AI analysis

**16 Fields:**

### Identification
- **Sender Email** (Email) - Email address of sender
- **Sender Name** (Single line text) - Name of sender
- **Subject** (Single line text) - Email subject line

### Content
- **Email Body** (Long text) - Full email text
- **Thread ID** (Single line text) - Gmail thread identifier
- **Thread Summary** (Long text) - Summary of thread topic

### Attachments
- **Has Attachment** (Checkbox) - Is there an attachment?
- **Attachment Type** (Single select)
  - Options: Contract, Invoice, Document, Other

### Financial
- **Extracted Amount** (Number) - Dollar amount if mentioned

### AI Analysis (from Claude)
- **AI Category** (Single select)
  - Options: Leads, Needs Action, Follow Up, Awaiting Response, Delegated, Read Only, References, Receipts, Subscriptions, Spam

- **Urgency** (Single select)
  - Options: Low, Medium, High

- **Summary** (Long text) - 2-sentence summary from Claude

- **Reply Needed** (Checkbox) - Does this need a response?

- **Draft Reply** (Long text) - Claude's suggested reply

- **AI Sentiment** (Single select)
  - Options: Positive, Neutral, Negative

### Status
- **Status** (Single select)
  - Options: New, In Progress, Done, Archived

### Timestamp
- **Timestamp** (Date/time) - When email was received

---

## TABLE 2: CONTACTS

**Purpose:** Track relationships and interaction history

**4 Fields:**

- **Email Address** (Email) - PRIMARY KEY
  - Make this field the primary key (default)
  - Unique identifier for each contact

- **Name** (Single line text) - Contact name

- **Relationship Stage** (Single select)
  - Options: Lead, Client, Inactive, Partner

- **Last Interaction Date** (Date) - When you last contacted them

**Why only 4 fields?**
- Keeps setup simple
- Scenario 1 only populates these 4
- Future fields can be added with formulas

---

## TABLE 3: DAILY METRICS

**Purpose:** Store daily analytics and reporting data

**10 Fields:**

### Tracking Date
- **Date** (Date) - The date being tracked (e.g., yesterday)

### Email Volume
- **Total Emails** (Number) - How many emails received

### Category Counts
- **Leads Count** (Number) - Emails categorized as "Leads"
- **Needs Action Count** (Number) - Emails needing action
- **Follow-ups Count** (Number) - Follow-up emails
- **Awaiting Response Count** (Number) - Waiting on someone else

### Processing
- **Attachments Processed** (Number) - Emails with attachments
- **Threads Active** (Number) - Unique conversation threads

### Maintenance
- **Emails Cleaned** (Number) - Old spam/subscriptions deleted
- **Contacts Flagged for Outreach** (Number) - Overdue contacts (future use)

**Example Daily Record:**
```
Date: June 14, 2026
Total Emails: 24
Leads Count: 2
Needs Action Count: 5
Follow-ups Count: 3
Awaiting Response Count: 4
Attachments Processed: 3
Threads Active: 18
Emails Cleaned: 12
Contacts Flagged: 0
```

---

## TABLE 4: FAILED EMAILS

**Purpose:** Track errors and failures for debugging

**7 Fields:**

- **Email ID** (Single line text) - Reference to original email
- **Sender Email** (Email) - Who sent it
- **Subject** (Single line text) - What it was about
- **Error Type** (Single select)
  - Options: Claude Failed, Airtable Failed, Label Failed
- **Error Message** (Long text) - Full error text from Make.com
- **Timestamp** (Date/time) - When error occurred
- **Status** (Single select)
  - Options: New, Reviewed, Resolved

**When entries appear here:**
- Claude analysis fails
- Airtable write fails
- Gmail label application fails

**Action:** Review, investigate, mark Resolved

---

## SETUP CHECKLIST

### Before Starting
- [ ] Airtable account created
- [ ] Base "AI Inbox OS" created

### Create Emails Table
- [ ] Create table "Emails"
- [ ] Add 16 fields with correct types
- [ ] Verify field names (case-sensitive)
- [ ] Test: Can add a sample record

### Create Contacts Table
- [ ] Create table "Contacts"
- [ ] Add 4 fields
- [ ] Set Email Address as primary key
- [ ] Test: Can add a contact

### Create Daily Metrics Table
- [ ] Create table "Daily Metrics"
- [ ] Add 10 fields
- [ ] Test: Can add a metrics record

### Create Failed Emails Table
- [ ] Create table "Failed Emails"
- [ ] Add 7 fields
- [ ] Test: Can add an error record

### Get API Credentials
- [ ] Go to Account Settings
- [ ] Generate Personal Access Token
- [ ] Copy Base ID from URL
- [ ] Save both securely

---

## FIELD TYPE REFERENCE

### Email
- Stores email addresses
- Validates format automatically
- Example: `angel@example.com`

### Single line text
- Short text (no line breaks)
- Good for: names, IDs, subjects
- Character limit: ~1000

### Long text
- Multi-line text
- Good for: email bodies, summaries, messages
- Character limit: very high

### Checkbox
- Boolean (true/false)
- Good for: flags, yes/no questions
- Appears as toggle in form

### Single select
- Choose ONE option from list
- Good for: status, categories, priorities
- Create options in field settings

### Date
- Calendar picker
- Stores: YYYY-MM-DD format
- Can show in different formats

### Date/time
- Calendar + time picker
- Stores: YYYY-MM-DD HH:MM:SS
- Good for: timestamps

### Number
- Integer or decimal
- Can set decimal places
- Good for: counts, amounts, metrics

---

## TIPS & TRICKS

### Organizing Fields

**Group related fields together:**
1. Identification fields first (Sender Email, Name, Subject)
2. Content fields next (Body, Thread)
3. AI Analysis fields (Category, Urgency, Summary)
4. Status fields last

This makes the form view cleaner.

### View Configuration

**Create Grid Views for:**
- Emails by Category (filter by AI Category)
- High Urgency Only (filter Urgency = High)
- Needs Reply (filter Reply Needed = true)

**Create Calendar View for:**
- Daily Metrics (by Date)
- Emails (by Timestamp)

### Search & Filter

Use filters to find:
- All emails from a sender
- All high-urgency emails
- All unanswered emails
- Emails with attachments
- Emails by category

### Automation (Future)

Airtable automations could:
- Auto-mark old emails as Archived
- Auto-flag overdue contacts
- Send Slack alerts for critical errors
- Create calendar events for follow-ups

---

## COMMON SETUP MISTAKES

❌ **Mistake:** Field names with spaces (e.g., "Sender Email")
✅ **Fix:** Use underscores or camelCase when mapping in Make.com

❌ **Mistake:** Wrong select options (typo in "Subscriptions")
✅ **Fix:** Copy-paste exact options from documentation

❌ **Mistake:** Wrong field type (Text instead of Email)
✅ **Fix:** Follow field type table above exactly

❌ **Mistake:** Missing primary key in Contacts
✅ **Fix:** Make sure Email Address is marked as primary key

---

## API KEY MANAGEMENT

### Generating API Key

1. Go to airtable.com/account
2. Scroll to "API"
3. Click "Generate token"
4. Give it a name (e.g., "Make.com")
5. Copy token immediately (won't show again)

### Using API Key

- Paste into Make.com Airtable connection
- Keep it secret (don't share)
- Can regenerate if compromised
- Can set scopes (read/write/admin)

### Base ID

Found in URL: `airtable.com/app/{BASE_ID}/`

Example: `appxmQLIynjSS6YE0`

---

## NEXT STEPS

1. Create all 4 tables
2. Configure all fields exactly as shown
3. Generate API key
4. Add to Make.com (see deployment.md)
5. Test with sample records

---

**Questions?** Check the troubleshooting section in `deployment.md`
