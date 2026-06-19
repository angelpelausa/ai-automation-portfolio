# API Integration Guide: AI Lead Scoring & Auto-Response

Detailed reference for configuring each API connection in Make.com.

---

## Overview

This scenario integrates 4 APIs:

1. **OpenAI API** — Score and categorize leads
2. **Airtable API** — Store lead data
3. **Resend API** — Send personalized emails
4. **Slack API** — Alert on hot leads

---

## 1. OpenAI API Configuration

### Setup

**Model:** gpt-3.5-turbo (fast, cheap, sufficient for lead scoring)

**Cost estimate:** ~$0.0005 per lead

### Prompt Structure

**System Prompt:**
```
You are a lead scoring AI assistant. Your job is to analyze incoming leads and return structured JSON data.

You MUST respond with ONLY valid JSON, no markdown, no explanation, no extra text.

The JSON structure must be:
{
  "score": <number 1-10>,
  "category": "<Hot|Warm|Cold>",
  "reason": "<2-3 sentence explanation>"
}

Scoring guidelines:
- Score 8-10 (Hot): Enterprise customer, urgent need, high budget, immediate timeline
- Score 5-7 (Warm): Mid-market, interested but evaluating, reasonable timeline
- Score 1-4 (Cold): Small business, just curious, unclear fit, distant timeline
```

**User Prompt Template (in Make.com):**
```
Analyze this lead inquiry and score it:

Name: {{name}}
Company: {{company}}
Message: {{message}}

Return JSON only.
```

### Make.com Configuration

```
Module: OpenAI - Create a completion

Model: gpt-3.5-turbo
Temperature: 0.3 (consistent, not creative)
Max tokens: 200 (sufficient for JSON)
Top P: 0.9 (default)
Frequency penalty: 0 (default)
Presence penalty: 0 (default)
```

### Output Fields

```json
{
  "choices": [
    {
      "message": {
        "content": "{\"score\": 8, \"category\": \"Hot\", \"reason\": \"Enterprise...\"}"
      }
    }
  ],
  "usage": {
    "prompt_tokens": 45,
    "completion_tokens": 28
  }
}
```

### How to Use Output in Make.com

In subsequent modules, reference the JSON:

```
{{1.choices[0].message.content}}
```

Then parse it with JSON Parser module.

### Common Issues

**Issue: Response includes markdown (```json``` wrappers)**
- Solution: Add to system prompt: "Never use markdown backticks"

**Issue: Score is missing or invalid**
- Solution: Ensure score is a number (1-10), not a string ("8" vs 8)

**Issue: Category doesn't match one of three options**
- Solution: Clarify in system prompt: "category MUST be exactly one of: Hot, Warm, Cold"

**Issue: OpenAI API returns 401**
- Solution: Verify API key is active and has credits remaining

---

## 2. Airtable API Configuration

### Setup

**Authentication:** Personal Access Token

**Scopes needed:**
- data:read
- data:write
- schema:read

### Base & Table Structure

**Base:** Lead Scoring System

**Table:** Leads

**Fields:**
| Field | Type | API Key |
|-------|------|---------|
| Email | Email | fldEmail |
| Name | Single Line | fldName |
| Company | Single Line | fldCompany |
| Message | Long Text | fldMessage |
| Score | Number | fldScore |
| Category | Single Select | fldCategory |
| Status | Single Select | fldStatus |
| Submitted At | Date | fldSubmitted |
| Response Sent | Checkbox | fldResponseSent |

### Create Record Module

```
Connection: Airtable - Lead Scoring
Base: Lead Scoring System (or base ID)
Table: Leads (or table ID)

Field Mappings:
- Email: {{email}}
- Name: {{name}}
- Company: {{company}}
- Message: {{message}}
- Score (1-10): {{2.score}} (from JSON Parser)
- Category: {{2.category}}
- Status: "New"
- Submitted At: {{now}}
- Response Sent: false
```

### Update Record Module

```
Record ID: {{4.id}} (from Create Record output)

Update Fields:
- Response Sent: true
```

### Output Fields

```json
{
  "id": "rec123456",
  "createdTime": "2026-06-17T10:30:00.000Z",
  "fields": {
    "Email": "john@company.com",
    "Name": "John Doe",
    "Score": 8,
    "Category": "Hot",
    "Status": "New"
  }
}
```

### Reference in Make.com

- Record ID: `{{4.id}}`
- Email field: `{{4.fields.Email}}`
- Score: `{{4.fields.Score}}`

### Common Issues

**Issue: "Invalid field name"**
- Solution: Field names are case-sensitive; verify exact spelling in Airtable

**Issue: Record created but score shows as text, not number**
- Solution: In field mapping, ensure score is treated as number: `{{tonumber(2.score)}}`

**Issue: Airtable API returns 401**
- Solution: Token may have expired; regenerate in Airtable settings

**Issue: Can't see base/table dropdown**
- Solution: Verify Airtable credentials are correctly saved; click refresh icon

---

## 3. Resend Email API Configuration

### Setup

**Authentication:** API Key

**Sender Email:** onboarding@yourdomain.com (must be verified in Resend)

**Cost:** $0.20 per 1,000 emails (free tier: 100/day)

### Email Module Configuration

```
Connection: Resend Email API
From: leads@yourdomain.com
To: {{email}}
Subject: Thank you for contacting {{company_name}}

HTML Body: [see templates below]
```

### Email Templates

**Hot Lead Template:**
```html
<h2>Hi {{name}},</h2>

<p>Thank you for reaching out! We're excited about the potential to work with {{company}}.</p>

<p><strong>Our team will prioritize your inquiry and contact you within 24 hours.</strong></p>

<p>In the meantime, feel free to:</p>
<ul>
  <li><a href="https://calendar.app/demo">Schedule a demo call</a></li>
  <li><a href="https://yoursite.com/case-studies">View our case studies</a></li>
  <li><a href="mailto:sales@yourdomain.com">Email our sales team directly</a></li>
</ul>

<p>Looking forward to connecting!</p>
<p>— {{your_name}}<br/>Sales Team</p>
```

**Warm Lead Template:**
```html
<h2>Hi {{name}},</h2>

<p>Thanks for your interest in working with us on {{company}}'s project.</p>

<p>We're currently evaluating opportunities and will review your request. We'll get back to you within 2-3 business days with next steps.</p>

<p>In the meantime, check out:</p>
<ul>
  <li><a href="https://yoursite.com/services">Our Services</a></li>
  <li><a href="https://yoursite.com/blog">Latest Blog Posts</a></li>
</ul>

<p>Thanks for reaching out!</p>
<p>— {{your_name}}</p>
```

**Cold Lead Template:**
```html
<h2>Hi {{name}},</h2>

<p>Thank you for contacting us about {{company}}.</p>

<p>We'll review your request and reach out if it's a good fit for our services.</p>

<p>In the meantime, feel free to explore:</p>
<ul>
  <li><a href="https://yoursite.com">Our Website</a></li>
  <li><a href="https://yoursite.com/contact">Contact Us</a></li>
</ul>

<p>Best,<br/>The Team</p>
```

### Dynamic Email Selection in Make.com

Use an IF module to select template:

```
IF: {{2.category}} = "Hot"
  THEN: Send Hot Lead email template
ELSE IF: {{2.category}} = "Warm"
  THEN: Send Warm Lead email template
ELSE:
  THEN: Send Cold Lead email template
```

### Output Fields

```json
{
  "id": "email123456",
  "from": "leads@yourdomain.com",
  "to": "john@company.com",
  "created_at": "2026-06-17T10:30:00Z"
}
```

### Common Issues

**Issue: Email bounces (invalid recipient)**
- Solution: Verify email address is correct; check for typos in form

**Issue: "Domain not verified"**
- Solution: Add SPF/DKIM records in Resend dashboard for your domain

**Issue: Email goes to spam**
- Solution: Use professional domain (not Gmail); include unsubscribe link; avoid spam keywords

**Issue: HTML formatting broken**
- Solution: Test email in Resend preview; use inline CSS only (no `<style>` tags)

---

## 4. Slack API Configuration

### Setup

**Authentication:** Webhook URL

**Channel:** #leads (create if doesn't exist)

**Permission:** Send messages

### Webhook Configuration

```
Webhook URL: https://hooks.slack.com/services/YOUR/WEBHOOK/URL

Message Format:
Channel: #leads (can be overridden per message)
Text: [see template below]
```

### Message Template

```
🔥 **HOT LEAD - {{score}}/10 Score**

*{{name}}* from *{{company}}*

_Message:_
{{message}}

*Next Steps:* Reply to lead within 24 hours
```

### Conditional Slack Alerts

In Make.com, add conditional:

```
IF: {{2.category}} = "Hot"
  THEN: Send Slack message
ELSE:
  THEN: Skip Slack
```

This ensures only hot leads generate Slack alerts.

### Output

```json
{
  "ok": true,
  "channel": "C123456",
  "ts": "1234567890.123456"
}
```

### Common Issues

**Issue: Webhook returns 404**
- Solution: Webhook URL may be invalid or expired; regenerate in Slack

**Issue: "Channel not found"**
- Solution: Channel name must include # prefix: `#leads`

**Issue: Message not posting**
- Solution: Bot may not have permissions; check channel member list

---

## Error Handling

### Add Error Handlers to Each Module

1. Click module → "Add error handler"
2. Route to: "Log error to console" or "Send email alert"
3. Include context: lead email, error type, timestamp

### Example Error Handler Message

```
Lead scoring failed for {{email}}

Error: {{error.message}}
Module: {{error.module}}
Timestamp: {{now}}

Action: Manually review lead in Airtable
```

---

## Rate Limiting & Quotas

| API | Limit | Impact |
|-----|-------|--------|
| OpenAI | 3,500 RPM | Slow down if 100+ leads/min |
| Airtable | 30 req/sec | Rarely exceeded |
| Resend | 100/day (free) | Upgrade for production |
| Slack | 1 msg/sec per channel | Not an issue |

For high-volume (1000+ leads/day), consider:
- Upgrading Resend plan
- Adding batch processing in Make.com
- Implementing queue system

---

## Security Best Practices

✅ **DO:**
- Store API keys in Make.com credentials (not in code)
- Rotate keys every 90 days
- Use Airtable read-only token if possible
- Monitor API usage for unusual activity

❌ **DON'T:**
- Commit API keys to GitHub
- Share keys via Slack/email
- Use same token for multiple projects
- Log sensitive data

---

## Testing Each API

### Test OpenAI Scoring

1. In Make.com, click OpenAI module
2. Click "Map" (edit mode)
3. Click "Test"
4. Verify output shows JSON with score, category, reason

### Test Airtable

1. Click Airtable "Create Record" module
2. Click "Test"
3. Check Airtable base — new record should appear
4. Verify all fields populated correctly

### Test Resend

1. Click Resend module
2. Click "Test"
3. Check inbox for test email
4. Verify HTML formatting is correct

### Test Slack

1. Click Slack module
2. Click "Test"
3. Check #leads channel for message
4. Verify formatting and content

---

## Reference Links

- [OpenAI API Docs](https://platform.openai.com/docs/api-reference)
- [Airtable API](https://airtable.com/api)
- [Resend Documentation](https://resend.com/docs)
- [Slack Incoming Webhooks](https://api.slack.com/messaging/webhooks)
- [Make.com Integrations](https://www.make.com/en/integrations)

---

**All APIs configured!** Your lead scoring system is ready to receive leads.
