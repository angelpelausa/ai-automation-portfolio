# Deployment Guide: AI Support Email Triager

Complete setup for Gmail-to-AI-to-Airtable support automation with Make.com.

---

## Prerequisites

- **Make.com account** (pro tier for 1000+ ops/month)
- **Gmail account** with support email (support@yourdomain.com)
- **OpenAI API key** (for email classification)
- **Airtable base** (for ticket storage)
- **Jira Cloud account** (for ticket creation)
- **Slack workspace** (for urgent alerts)
- **30 minutes** setup time

---

## Part 1: Gmail Setup

### Step 1.1: Create Support Email Label

1. Go to Gmail → Settings → Labels
2. Click "Create new label"
3. Name: `[Support] Unread`
4. Create another: `[Support] Urgent`
5. Create another: `[Support] Processed`

### Step 1.2: Enable Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create project: "Support Triager"
3. Enable: Gmail API
4. Create Service Account (or OAuth for your Gmail)
5. Generate credentials (JSON file or OAuth token)

---

## Part 2: Airtable Setup

### Create Tickets Table

| Field | Type |
|-------|------|
| Ticket ID | Autonumber |
| Email | Email |
| Sender Name | Single Line |
| Subject | Single Line |
| Body | Long Text |
| Urgency Score | Number (1-10) |
| Category | Single Select (Urgent, Billing, Technical, General) |
| Status | Single Select (New, In Progress, Done) |
| AI Summary | Long Text |
| Jira Ticket | Single Line |
| Created At | Created time |
| Resolved At | Date |

---

## Part 3: Jira Setup

1. Go to Jira Cloud
2. Create project key: `SUPPORT`
3. Create issue type: `Support Ticket`
4. Generate API token at atlassian.com/account
5. Note project URL and API token

---

## Part 4: Make.com Scenario

### Module 1: Gmail - Watch Emails

```
Folder: Inbox
Mark Read: No
Limit: 10
```

### Module 2: OpenAI Classify Email

**Prompt:**
```
Classify this support email and return JSON:
{
  "urgency": 1-10,
  "category": "Urgent|Billing|Technical|General",
  "summary": "1-sentence summary",
  "suggested_response": "2-3 sentences"
}

Email:
Subject: {{subject}}
Body: {{body}}
```

### Module 3: JSON Parser

```
Input: {{2.choices[0].message.content}}
```

### Module 4: Airtable - Create Ticket

```
Email: {{from}}
Sender Name: {{fromName}}
Subject: {{subject}}
Body: {{plainTextBody}}
Urgency Score: {{3.urgency}}
Category: {{3.category}}
AI Summary: {{3.summary}}
Status: New
```

### Module 5: Conditional Router

```
IF: {{3.urgency}} >= 8
  THEN: Go to Urgent Path
ELSE IF: {{3.category}} = "Billing"
  THEN: Go to Billing Path
ELSE:
  THEN: Go to Standard Path
```

### Module 6a: Urgent Path - Create Jira Ticket

```
Summary: [URGENT] {{subject}}
Description: {{plainTextBody}}
Priority: Highest
```

### Module 6b: Send Slack Alert

```
Channel: #urgent-support
Message: 🚨 {{3.category}} - {{urgency}}/10 - {{subject}}
```

### Module 7: Auto-Response Email (Resend)

```
TO: {{from}}
Subject: Re: {{subject}}
Body: We received your email and prioritize urgent issues.
```

### Module 8: Apply Gmail Label

```
IF: {{3.urgency}} >= 8
  THEN: Apply label "[Support] Urgent"
ELSE:
  THEN: Apply label "[Support] Processed"
```

---

## Part 5: Testing

1. Send test email to support@yourdomain.com with "URGENT: Down!" in subject
2. Check:
   - [ ] Email appears in Airtable Tickets table
   - [ ] Urgency score is 8+
   - [ ] Category is "Urgent"
   - [ ] Jira ticket created
   - [ ] Slack alert posted
   - [ ] Confirmation email received

---

## Part 6: Error Handling

Add error handlers to:
- OpenAI module (if API fails)
- Airtable module (if write fails)
- Jira module (if ticket creation fails)
- Slack module (optional)

Route all errors to: "Log to console" + "Send email alert to admin"

---

## Deployment Checklist

- [ ] Gmail API configured
- [ ] Airtable base created with Tickets table
- [ ] Jira project and API token ready
- [ ] Make.com scenario built with 8 modules
- [ ] All credentials added to Make.com
- [ ] Test email sent successfully
- [ ] Scenario turned ON
- [ ] Daily monitoring plan in place

---

**Live!** Support emails now auto-triage with AI.
