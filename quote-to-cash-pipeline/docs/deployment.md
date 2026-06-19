# Deployment Guide: Quote-to-Cash Automation Pipeline

Complete setup for automating quotes, contracts, and invoicing with n8n.

---

## Prerequisites

- **n8n instance** (self-hosted via Docker or cloud)
- **Google Workspace** (Forms, Docs, Gmail)
- **OpenAI API key** (for pricing calculation)
- **Airtable base** (for transaction logging)
- **Google Drive** (for document templates)
- **Slack workspace** (for notifications)
- **30-45 minutes** setup time

---

## Part 1: Google Setup

### Step 1.1: Create Google Form

Create form with fields:
- Product/Service (Multiple choice)
- Quantity (Number)
- Client Name (Text)
- Client Email (Email)
- Special Requirements (Paragraph)

### Step 1.2: Create Google Docs Templates

**Quote Template:**
```
QUOTE

Date: [AUTO]
Quote ID: [AUTO]

To: {{clientName}}

Services:
{{serviceDescription}}

Total: PHP {{totalPrice}}

Valid for 7 days.
```

**Contract Template:**
```
AGREEMENT

This agreement is between [Your Company] and {{clientName}}.

Scope: {{serviceDescription}}
Fee: PHP {{totalPrice}}
Start Date: {{startDate}}
Deadline: {{deadline}}

Terms:
- 50% deposit due at signing
- Balance due upon completion
- Cancellation requires 7 days notice

Signatures: [spaces for signing]
```

Save both templates to Google Drive and note their IDs.

### Step 1.3: Enable APIs

1. Google Cloud Console → Enable APIs:
   - Google Forms API
   - Google Docs API
   - Gmail API
   - Google Drive API

---

## Part 2: Airtable Setup

### Create Transactions Table

| Field | Type |
|-------|------|
| Quote ID | Autonumber |
| Client Name | Single Line |
| Service | Single Line |
| Quantity | Number |
| Unit Price | Currency |
| Total | Formula |
| Discount | Number |
| Final Price | Formula |
| Status | Single Select (Quote, Approved, Contract, Invoiced) |
| Quote PDF | Attachment |
| Contract PDF | Attachment |
| Created At | Date |
| Approved At | Date |
| Completed At | Date |

---

## Part 3: n8n Scenario

### Module 1: Google Forms Watch

```
Form ID: [Your form ID]
```

### Module 2: OpenAI Pricing Calculator

**Prompt:**
```
Calculate quote pricing:

Service: {{service}}
Quantity: {{quantity}}
Base rates: Development=$100/hr, Design=$80/hr, Consulting=$120/hr

Return JSON only:
{
  "unitPrice": number,
  "total": number,
  "description": "string"
}
```

### Module 3: JSON Parser

```
Input: {{2.choices[0].message.content}}
```

### Module 4: Google Docs - Generate Quote

```
Template ID: [Quote template ID]
Replace text:
  {{clientName}} → {{name}}
  {{serviceDescription}} → {{3.description}}
  {{totalPrice}} → {{3.total}}
```

### Module 5: Convert to PDF

```
Input: Google Doc
Output: PDF file
```

### Module 6: Email Quote for Approval

```
To: {{email}}
Subject: Your Quote - PHP {{3.total}}
Attachment: {{5.pdf}}
Body: Please review and reply to approve.
```

### Module 7: Wait for Approval

```
Wait for email response with "approve" keyword
Or webhook trigger from approval button
```

### Module 8: Generate Contract

```
Template ID: [Contract template ID]
Fill same data as quote
Convert to PDF
```

### Module 9: Send Contract for Signing

```
To: {{email}}
Subject: Service Agreement - Ready to Sign
Attachment: {{8.pdf}}
```

### Module 10: Airtable - Log Transaction

```
Quote ID: {{1.id}}
Client Name: {{name}}
Service: {{service}}
Quantity: {{quantity}}
Unit Price: {{3.unitPrice}}
Total: {{3.total}}
Status: Approved
Quote PDF: {{5.pdf URL}}
Approved At: {{now}}
```

### Module 11: Slack Notification

```
Channel: #deals
Message: Deal Approved: {{name}} - PHP {{3.total}}
```

---

## Part 4: Testing

1. Submit test form:
   - Name: "Test Client"
   - Service: "Development"
   - Quantity: 10 hours
   - Email: your-email@gmail.com

2. Check:
   - [ ] Quote PDF generated
   - [ ] Email received with quote
   - [ ] Reply "approve" to quote email
   - [ ] Contract PDF generated
   - [ ] Contract email sent
   - [ ] Transaction logged in Airtable
   - [ ] Slack notification posted

---

## Part 5: Error Handling

Add error handlers to:
- OpenAI module (pricing calculation)
- Google Docs modules (document generation)
- Email modules
- Airtable module

All errors → Log to console + Slack alert

---

## Deployment Checklist

- [ ] Google Form created
- [ ] Google Docs templates prepared
- [ ] Google APIs enabled
- [ ] Airtable base with Transactions table
- [ ] n8n scenario built (11 modules)
- [ ] All credentials configured
- [ ] Test quote generated successfully
- [ ] Scenario turned ON

---

**Live!** Quotes now generate automatically from form submissions.

Next steps:
1. Integrate with payment gateway (Stripe/PayPal) for invoicing
2. Add e-signature (DocuSign integration)
3. Set up recurring invoices for retainers

---
