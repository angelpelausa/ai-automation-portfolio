# Deployment Guide: AI Lead Scoring & Auto-Response System

Complete step-by-step setup to get the lead scoring automation running on Make.com.

---

## Prerequisites

Before starting, you'll need:

- **Make.com account** (free or paid plan)
- **Next.js 14+ environment** (for frontend, optional if using hosted form)
- **OpenAI API key** (for embeddings and model access)
- **Airtable account and base** (for lead database)
- **Resend account** (for sending response emails)
- **Slack workspace** (for hot lead alerts, optional)
- **30-45 minutes** of setup time

---

## Part 1: Setting Up External APIs

### Step 1.1: OpenAI API Setup

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Go to "API Keys" → "Create new secret key"
4. Copy the key — save it securely
5. Go to "Billing" → "Usage limits" → Set usage limit (e.g., $50/month)

**Note:** You'll use `gpt-3.5-turbo` model for lead scoring

### Step 1.2: Resend Email Setup

1. Go to [Resend.com](https://resend.com/)
2. Sign up with your email
3. Verify email
4. Go to "API Keys" → "Create API Key"
5. Name it: `lead-scoring`
6. Copy the key — save it securely
7. Go to "Domains" → configure sender email (or use default)

### Step 1.3: Airtable Setup

1. Go to [Airtable.com](https://airtable.com/)
2. Create a new base: "Lead Scoring System"
3. Create a table: "Leads" with these fields:

| Field Name | Type | Notes |
|---|---|---|
| Email | Email | Primary field, unique |
| Name | Single Line | Lead name |
| Company | Single Line | Company/organization |
| Message | Long Text | Lead inquiry |
| Score (1-10) | Number | AI-generated score |
| Category | Single Select | Hot, Warm, Cold |
| Status | Single Select | New, Replied, Qualified, Lost |
| Submitted At | Date | When lead came in |
| Response Sent | Checkbox | Was email sent? |
| Notes | Long Text | Internal notes |

4. Click "Share" button
5. Go to "Settings" → "Personal Access Tokens"
6. Create token with scopes: data:read, data:write, schema:read
7. Copy token — save it securely

### Step 1.4: Slack Setup (Optional)

1. Go to your Slack workspace
2. Click workspace name → "Settings" → "Manage Apps"
3. Click "Build" → "Create New App"
4. Choose "From Scratch"
5. Name: `Lead Scoring Bot`
6. Select your workspace
7. Go to "Incoming Webhooks" → "Add New Webhook to Workspace"
8. Select channel: `#leads` or `#sales`
9. Copy webhook URL — save it securely

---

## Part 2: Setting Up Make.com

### Step 2.1: Create Make.com Account

1. Go to [Make.com](https://make.com/)
2. Sign up with email
3. Verify email
4. Create new scenario: "Lead Scoring & Response"

### Step 2.2: Add API Credentials to Make.com

**OpenAI Credentials:**
1. Click "Connections" (left sidebar)
2. Click "Create" → Search "OpenAI"
3. Fill in:
   - API Key: (from Step 1.1)
   - Click "Save"

Name it: `OpenAI - Lead Scoring`

**Resend Credentials:**
1. Click "Create" → Search "Resend"
2. Fill in:
   - API Key: (from Step 1.2)
   - Click "Save"

Name it: `Resend Email API`

**Airtable Credentials:**
1. Click "Create" → Search "Airtable"
2. Fill in:
   - Personal Access Token: (from Step 1.3)
   - Click "Save"

Name it: `Airtable - Lead Scoring`

**Slack Credentials (Optional):**
1. Click "Create" → Search "Slack"
2. Fill in:
   - Webhook URL: (from Step 1.4)
   - Click "Save"

Name it: `Slack Webhooks`

---

## Part 3: Building the Next.js Frontend (Optional)

If you want a custom lead form instead of a basic HTML form:

### Step 3.1: Create Next.js Project

```bash
npx create-next-app@latest lead-scoring --typescript
cd lead-scoring
npm install
```

### Step 3.2: Create Lead Form Component

Create file: `app/components/LeadForm.tsx`

```typescript
'use client'
import { useState } from 'react'

export default function LeadForm() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    company: '',
    message: ''
  })
  const [loading, setLoading] = useState(false)
  const [submitted, setSubmitted] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    
    try {
      const response = await fetch('/api/submit-lead', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      })
      
      if (response.ok) {
        setSubmitted(true)
        setFormData({ name: '', email: '', company: '', message: '' })
      }
    } catch (error) {
      console.error('Error:', error)
    } finally {
      setLoading(false)
    }
  }

  if (submitted) {
    return (
      <div className="p-6 bg-green-50 rounded-lg">
        <h2 className="text-2xl font-bold text-green-800">Thank you!</h2>
        <p className="text-green-700">We'll get back to you shortly.</p>
      </div>
    )
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4 max-w-md">
      <div>
        <label className="block text-sm font-medium">Name</label>
        <input
          type="text"
          value={formData.name}
          onChange={(e) => setFormData({...formData, name: e.target.value})}
          required
          className="w-full px-3 py-2 border rounded-lg"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium">Email</label>
        <input
          type="email"
          value={formData.email}
          onChange={(e) => setFormData({...formData, email: e.target.value})}
          required
          className="w-full px-3 py-2 border rounded-lg"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium">Company</label>
        <input
          type="text"
          value={formData.company}
          onChange={(e) => setFormData({...formData, company: e.target.value})}
          required
          className="w-full px-3 py-2 border rounded-lg"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium">Message</label>
        <textarea
          value={formData.message}
          onChange={(e) => setFormData({...formData, message: e.target.value})}
          required
          rows={4}
          className="w-full px-3 py-2 border rounded-lg"
        />
      </div>
      
      <button
        type="submit"
        disabled={loading}
        className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
      >
        {loading ? 'Submitting...' : 'Submit'}
      </button>
    </form>
  )
}
```

### Step 3.3: Create API Route for Form Submission

Create file: `app/api/submit-lead/route.ts`

```typescript
export async function POST(request: Request) {
  const data = await request.json()
  
  // Trigger Make.com webhook
  const makeWebhookUrl = process.env.MAKE_WEBHOOK_URL
  
  try {
    const response = await fetch(makeWebhookUrl!, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    })
    
    if (response.ok) {
      return Response.json({ success: true })
    } else {
      return Response.json({ error: 'Failed to submit' }, { status: 500 })
    }
  } catch (error) {
    console.error('Error:', error)
    return Response.json({ error: 'Server error' }, { status: 500 })
  }
}
```

### Step 3.4: Deploy Next.js (Vercel)

```bash
npm install -g vercel
vercel
# Follow prompts to deploy
# Copy your deployment URL
```

---

## Part 4: Building the Make.com Scenario

### Step 4.1: Create Webhook Trigger

1. Create new scenario in Make.com
2. Click "+" to add module
3. Search "Webhooks" → "Custom Webhook"
4. Give it a name: "Lead Submission"
5. Copy the webhook URL
6. If using Next.js, paste URL in `.env.local`:
   ```
   MAKE_WEBHOOK_URL=https://hook.make.com/...
   ```
7. Click "Save"

### Step 4.2: Add OpenAI Scoring Module

1. Click "+" → Search "OpenAI"
2. Select "Create a completion"
3. Configure:
   ```
   Model: gpt-3.5-turbo
   
   Messages:
   [
     {
       "role": "system",
       "content": "You are a lead scoring AI. Analyze the lead and return JSON only: {\"score\": 1-10, \"category\": \"Hot|Warm|Cold\", \"reason\": \"brief reason\"}"
     },
     {
       "role": "user", 
       "content": "Name: {{name}}\nCompany: {{company}}\nMessage: {{message}}"
     }
   ]
   
   Temperature: 0.3
   ```
4. Click "Save"

### Step 4.3: Add JSON Parser

1. Click "+" → Search "JSON"
2. Select "Parse JSON"
3. Configure:
   ```
   JSON String: {{1.choices[0].message.content}}
   ```
4. Click "Save"

### Step 4.4: Add Airtable Module

1. Click "+" → Search "Airtable"
2. Select "Create a record"
3. Configure:
   ```
   Connection: Airtable - Lead Scoring
   Base: Lead Scoring System
   Table: Leads
   
   Email: {{email}}
   Name: {{name}}
   Company: {{company}}
   Message: {{message}}
   Score (1-10): {{2.score}}
   Category: {{2.category}}
   Status: New
   Submitted At: {{now}}
   Response Sent: No
   ```
4. Click "Save"

### Step 4.5: Add Resend Email Module

1. Click "+" → Search "Resend"
2. Select "Send an email"
3. Configure:
   ```
   From: leads@yourdomain.com
   To: {{email}}
   Subject: Re: {{company}} Inquiry
   
   HTML Body:
   <h2>Hi {{name}},</h2>
   <p>Thanks for reaching out! We received your inquiry about {{company}}.</p>
   
   {{if(2.category = "Hot")}}
   <p><strong>Our team will prioritize your request and get back to you within 24 hours.</strong></p>
   {{endif}}
   
   {{if(2.category = "Warm")}}
   <p>We'll review your request and follow up within 2-3 business days.</p>
   {{endif}}
   
   {{if(2.category = "Cold")}}
   <p>We'll review your request and reach out if it's a good fit for our services.</p>
   {{endif}}
   
   <p>Best regards,<br/>The Team</p>
   ```
4. Click "Save"

### Step 4.6: Add Slack Notification (Hot Leads Only)

1. Click "+" → Search "Slack"
2. Select "Post a message"
3. Add conditional:
   ```
   IF: {{2.category}} = "Hot"
   ```
4. Configure:
   ```
   Webhook URL: {{connection}}
   Channel: #leads
   
   Message:
   🔥 **HOT LEAD**
   Name: {{name}}
   Company: {{company}}
   Score: {{2.score}}/10
   
   {{message}}
   ```
5. Click "Save"

### Step 4.7: Update Airtable Record

1. Click "+" → Search "Airtable"
2. Select "Update a record"
3. Configure:
   ```
   Record ID: {{4.id}} (from Create Record step)
   Response Sent: Yes
   ```
4. Click "Save"

### Step 4.8: Add Error Handlers

For each critical module, add error handler:
1. Click module → "Add error handler"
2. Set to "Log an error" or "Send alert to email"
3. Message: "Lead scoring failed for {{email}}"

---

## Part 5: Testing the System

### Test 1: Submit Test Lead

1. Go to your lead form (Next.js or Make.com link)
2. Fill in:
   - Name: "John Test"
   - Email: your-email@gmail.com
   - Company: "Test Corp"
   - Message: "We're interested in your services"
3. Submit form

### Test 2: Verify Each Step

- [ ] Make.com scenario executes (check execution history)
- [ ] OpenAI returns score 1-10 and category
- [ ] Lead appears in Airtable "Leads" table
- [ ] Confirmation email received in inbox
- [ ] If "Hot", Slack message posted to #leads

### Test 3: Test Different Lead Types

Submit 3 more leads with different messages:
1. **Hot lead:** "We need this ASAP for our enterprise customer"
2. **Warm lead:** "Interested, but still evaluating options"
3. **Cold lead:** "Just curious about your services"

Verify scores differ accordingly.

---

## Part 6: Deployment

### Option 1: Next.js Deployed (Recommended)

```bash
# Set environment variables in Vercel dashboard:
MAKE_WEBHOOK_URL=https://hook.make.com/...
NEXT_PUBLIC_API_URL=https://your-app.vercel.app

# Deploy
vercel --prod

# Share form: https://your-app.vercel.app/
```

### Option 2: Make.com Public Link

1. In Make.com, get the webhook URL
2. Share directly: `https://hook.make.com/...`
3. Clients can POST to this URL

### Option 3: Embed on Website

```html
<form action="https://hook.make.com/..." method="POST">
  <input type="text" name="name" required />
  <input type="email" name="email" required />
  <input type="text" name="company" required />
  <textarea name="message" required></textarea>
  <button type="submit">Submit</button>
</form>
```

---

## Part 7: Post-Setup Verification

### Checklist

- [ ] OpenAI API key configured in Make.com
- [ ] Resend API key configured
- [ ] Airtable connection and base created
- [ ] Make.com scenario modules all connected
- [ ] Test lead submitted successfully
- [ ] Lead appears in Airtable
- [ ] Confirmation email received
- [ ] Hot leads alert in Slack
- [ ] Scenario is turned ON (blue toggle)

---

## Part 8: Daily Operations

1. **Client submits lead** via form
2. **Make.com receives** webhook
3. **OpenAI scores** lead (1-10, Hot/Warm/Cold)
4. **Airtable stores** lead with score
5. **Email sent** automatically (personalized per category)
6. **Slack alerts** for Hot leads
7. **Sales team** follows up with Hot leads within 24 hours

**Zero manual work** — everything is automated.

---

## Troubleshooting

**Form submission not triggering?**
- Check Make.com webhook URL is correctly configured
- Verify Next.js API route sends to correct webhook
- Test webhook URL directly in browser

**OpenAI not scoring?**
- Verify API key is active and has balance
- Check rate limits (default: 3,500 RPM)
- Look at Make.com execution history for error

**Leads not appearing in Airtable?**
- Verify Airtable token is still valid
- Check base and table names match exactly
- Field names must match configuration

**Emails not sending?**
- Verify Resend API key is active
- Check sender domain is verified in Resend
- Review Resend dashboard for bounces

---

## Next Steps

1. Monitor first week of lead submissions
2. Adjust OpenAI prompt based on scoring accuracy
3. Refine email templates per lead category
4. Add more fields to Airtable as needed (phone, budget, etc.)
5. Scale to multiple channels (website, ads, referrals)

---

## Support Resources

- [Make.com Documentation](https://www.make.com/en/help)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [Airtable API](https://airtable.com/api)
- [Resend Documentation](https://resend.com/docs)
- [Next.js Guide](https://nextjs.org/docs)

---

**Deployment completed!** Your lead scoring automation is live.
