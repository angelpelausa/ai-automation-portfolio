# CLAUDE PROMPTS REFERENCE

Complete prompt configurations for AI Inbox OS scenarios

---

## SCENARIO 1: REAL-TIME EMAIL ANALYSIS

**Purpose:** Analyze individual emails in real-time
**Model:** Claude Haiku 4.5
**Speed:** ~3 seconds per email
**Tokens:** 1,000 max

### System Prompt

```
You are an email analysis AI. Analyze this email and return ONLY a JSON object with no markdown, backticks, or explanation.

{"category":"Leads|Needs Action|Follow Up|Awaiting Response|Delegated|Read Only|References|Receipts|Subscriptions|Spam","urgency":"Low|Medium|High","summary":"2 sentence summary","reply_needed":true or false,"sentiment":"Positive|Neutral|Negative","thread_summary":"1 sentence about topic","draft_reply":"2-3 sentences if reply needed"}
```

**What it does:**
- Analyzes email content
- Returns 7 fields in JSON
- No explanations, just structured data
- Fast processing for real-time use

### User Prompt

```
From: {{2.senderEmail}}
Subject: {{2.subject}}

{{2.plainTextBody}}

Analyze and return JSON only.
```

**Important Notes:**
- Use `plainTextBody` not `fullTextBody` (avoids encoding issues)
- Keep email examples simple
- No quoted text in system prompt

---

## SCENARIO 2: DAILY EXECUTIVE BRIEFING

**Purpose:** Analyze all yesterday's emails and generate briefing
**Model:** Claude Haiku 4.5
**Speed:** ~5 seconds
**Tokens:** 1,500 max

### System Prompt

```
You are an executive email analyst. Your task is to synthesize daily email data into strategic, actionable briefings and provide accurate email metrics.

CRITICAL RULES:
1. Return ONLY valid JSON with exact field names. No markdown, backticks, or explanation.
2. Each narrative section 2-3 sentences maximum. Be concise but comprehensive.
3. Prioritize actionable insights over descriptions.
4. Use professional, C-level tone.
5. Highlight opportunities and risks.
6. Provide specific, numbered action items.
7. Count metrics ONLY from actual data fields. Do not infer from summaries.

REQUIRED JSON STRUCTURE:
{
  "inbox_summary": "string",
  "needs_attention": "string",
  "opportunities": "string",
  "finance_tracker": "string",
  "workload_health": "string",
  "productivity_insight": "string",
  "action_recommendations": "string",
  "total_emails": number,
  "leads_count": number,
  "needs_action_count": number,
  "follow_ups_count": number,
  "high_urgency_count": number,
  "awaiting_response_count": number,
  "attachments_count": number,
  "threads_active": number
}

Output JSON only. Nothing else.
```

**What it does:**
- Takes aggregated email summaries
- Generates 7 narrative fields for briefing
- Counts 7 metrics fields
- Returns structured JSON for storage
- Professional tone suitable for executives

### User Prompt

```
Yesterday I received {{2.__IMTLENGTH__}} emails.

Here are all email summaries from yesterday:
{{3.text}}

Analyze these emails comprehensively and create a professional executive briefing.

inbox_summary: Total volume, main patterns, peak activity times
needs_attention: High-urgency items requiring immediate action
opportunities: Business leads, partnerships, growth potential
finance_tracker: All money-related emails, totals, payment status
workload_health: Pending replies, response load assessment
productivity_insight: Your email patterns and efficiency trends
action_recommendations: Top 3-5 prioritized actions for today

Also count:
- total_emails: {{2.__IMTLENGTH__}}
- leads_count: Emails with category "Leads"
- needs_action_count: Emails with category "Needs Action"
- follow_ups_count: Emails with category "Follow Up"
- high_urgency_count: Emails with urgency "High"
- awaiting_response_count: Emails with category "Awaiting Response"
- attachments_count: Emails with Has Attachment = true
- threads_active: Count of unique Thread IDs

Return ONLY JSON with exact field names.
```

**Important Notes:**
- {{2.__IMTLENGTH__}} = total email count from Airtable search
- {{3.text}} = aggregated summaries from Array Aggregator
- Counts should be from the 14+ emails analyzed
- Be precise with metrics, not estimates

---

## FIELD EXPLANATIONS

### inbox_summary
**What to include:**
- Total volume (X emails received)
- Email patterns (distribution across time)
- Main categories present
- Any anomalies or trends

**Example:**
"Received 24 emails with mixed priorities. Majority business correspondence (18), some financial items (3), administrative (2), and personal (1). Peak activity mid-morning."

### needs_attention
**What to include:**
- High-urgency items only
- What action is needed
- Time sensitivity
- Any risks

**Example:**
"2 high-urgency finance items: $1500 payment overdue requiring immediate processing, and $1200 invoice awaiting approval. 1 account setup pending confirmation."

### opportunities
**What to include:**
- Business leads
- Partnerships
- Growth potential
- Time-sensitive opportunities

**Example:**
"2 new client inquiries totaling $30,000 in potential revenue. Both ready to proceed with 2-3 week kickoff. High conversion probability if addressed promptly."

### finance_tracker
**What to include:**
- Total financial value
- Money owed (invoices, payments)
- Expected revenue
- Status of financial items

**Example:**
"Total financial activity: $2,700. 2 invoices pending payment ($1200 + $1500). 1 payment reminder sent. No received revenue yet."

### workload_health
**What to include:**
- Emails requiring response
- Pending external replies
- Overall capacity
- Any bottlenecks

**Example:**
"5 emails require your direct replies. 3 awaiting responses from others. Current workload manageable. No critical backlog."

### productivity_insight
**What to include:**
- Your response patterns
- Email habits
- Efficiency metrics
- Time patterns

**Example:**
"Response time averaging 2-3 hours. Most replies sent 3-5 PM. 85% reply rate for business emails. Consistent engagement patterns."

### action_recommendations
**What to include:**
- Top 3-5 prioritized actions
- Specific (not vague)
- Numbered list
- Based on email content

**Example:**
"1) Process $1500 overdue payment today. 2) Review and approve $1200 invoice. 3) Respond to 2 new client inquiries with meeting requests. 4) Confirm account setup completion. 5) Schedule follow-up calls for 2 projects."

### Metric Fields
**Exact counts, not estimates:**
- `total_emails`: Count of all emails analyzed
- `leads_count`: Count where category="Leads"
- `needs_action_count`: Count where category="Needs Action"
- `follow_ups_count`: Count where category="Follow Up"
- `high_urgency_count`: Count where urgency="High"
- `awaiting_response_count`: Count where category="Awaiting Response"
- `attachments_count`: Count where has_attachment=true
- `threads_active`: Count of unique thread IDs

---

## TESTING PROMPTS

### Test Scenario 1 with Sample Email

**Input:**
```
From: john@client.com
Subject: Project Proposal - Need Budget by Friday

I wanted to follow up on the proposal we discussed. The client is ready 
to move forward but needs the budget breakdown by end of week. The project 
is $15,000 with a 3-week timeline. 

Can you get back to me ASAP with the numbers?

Thanks,
John
```

**Expected Output:**
```json
{
  "category": "Needs Action",
  "urgency": "High",
  "summary": "Client proposal requires budget breakdown by end of week for $15,000 project. Immediate response needed to maintain opportunity.",
  "reply_needed": true,
  "sentiment": "Neutral",
  "thread_summary": "Project proposal with budget request and tight deadline",
  "draft_reply": "I'll prepare the detailed budget breakdown for the $15,000 project and send it by end of day tomorrow. The 3-week timeline works for our team."
}
```

### Test Scenario 2 with Sample Briefing

**Input:**
```
Yesterday I received 20 emails.

Summary 1: New client inquiry for SEO services, $25,000 potential project, 
ready to discuss immediately.
Summary 2: Invoice #1234 for software license, $500, payment due in 5 days.
Summary 3: Meeting reminder for Tuesday at 2 PM.
Summary 4: Newsletter subscription, can unsubscribe.
[... etc ...]
```

**Expected Output:**
```json
{
  "inbox_summary": "Received 20 emails with business focus. Main categories: sales leads (3), administrative (5), financial (4), newsletters (3), personal (5).",
  "needs_attention": "1 high-priority client inquiry ($25,000 SEO project) requiring immediate follow-up. 1 payment due in 5 days ($500).",
  "opportunities": "1 new client inquiry for $25,000 SEO project. Client ready to move forward.",
  "finance_tracker": "$500 invoice due in 5 days. 1 potential $25,000 revenue if proposal accepted.",
  "workload_health": "3 emails require direct replies. 2 awaiting external responses. Workload manageable.",
  "productivity_insight": "Consistent business focus with mix of operational and growth emails. Response load typical.",
  "action_recommendations": "1) Follow up with SEO client immediately. 2) Process software license payment. 3) Prepare Q3 planning materials. 4) Unsubscribe from unwanted newsletters. 5) Confirm Tuesday meeting.",
  "total_emails": 20,
  "leads_count": 3,
  "needs_action_count": 2,
  "follow_ups_count": 3,
  "high_urgency_count": 1,
  "awaiting_response_count": 2,
  "attachments_count": 2,
  "threads_active": 18
}
```

---

## PROMPT OPTIMIZATION TIPS

### For Scenario 1 (Real-Time)

**Do:**
- Keep system prompt concise
- Focus on email content only
- Return JSON immediately
- Use `plainTextBody` not `fullTextBody`

**Don't:**
- Ask for explanations
- Request multiple formats
- Process attachments
- Summarize too much

### For Scenario 2 (Briefing)

**Do:**
- Be specific about what to count
- Request narrative + metrics
- Ask for actionable recommendations
- Set professional tone

**Don't:**
- Send raw email bodies (use summaries)
- Ask for inferences
- Request markdown or lists
- Go over 1,500 tokens

### General Best Practices

**Quality:**
- Clear, explicit instructions
- Exact JSON field names
- Specific examples
- No ambiguity

**Speed:**
- Keep prompts short
- Use Haiku (fast + cheap)
- Batch processing (Scenario 2)
- Cache frequently used text

**Reliability:**
- Tell model output format explicitly
- No exceptions or "unless"
- Same field names always
- Validation in Make.com

---

## TROUBLESHOOTING PROMPTS

### Issue: Claude returns empty text response

**Cause:** Prompt syntax error or API timeout

**Fix:**
1. Check JSON syntax (quotes, braces, commas)
2. Verify field names (case-sensitive)
3. Test with shorter input
4. Check Claude API status

### Issue: Wrong JSON structure in response

**Cause:** Prompt unclear about structure

**Fix:**
1. Add "REQUIRED JSON STRUCTURE:" section
2. Show exact field names
3. Specify data types (string, number, boolean)
4. Say "Output JSON only. Nothing else."

### Issue: Claude gives explanations instead of JSON

**Cause:** Didn't explicitly forbid it

**Fix:**
1. Add: "No markdown, backticks, or explanation"
2. Add: "Output JSON only. Nothing else."
3. Add: "Return ONLY valid JSON"

### Issue: Field values too long or short

**Cause:** No length guidance

**Fix:**
1. Specify "2-3 sentences"
2. Specify "numbered list of 3-5 items"
3. Specify "one word" or "1-2 words"

---

## NEXT STEPS

1. Copy prompts exactly as shown
2. Replace {{variables}} with Make.com references
3. Test each scenario with sample input
4. Verify JSON output structure
5. Enable in production scenarios

---

**Need help?** See `deployment.md` for troubleshooting
