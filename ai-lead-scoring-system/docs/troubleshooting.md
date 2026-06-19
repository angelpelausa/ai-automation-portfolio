# Troubleshooting Guide: AI Lead Scoring & Auto-Response

Common issues, diagnostics, and solutions.

---

## Quick Diagnostic Checklist

When something breaks:

- [ ] Did lead form receive submission? (Check Make.com execution history)
- [ ] Did Make.com scenario execute? (Look for recent run in history)
- [ ] Which module failed? (Look for red "X")
- [ ] What was the error message? (Click failed module to see details)
- [ ] Is scenario turned ON? (Check blue toggle)

---

## Issue 1: Lead Form Not Submitting

### Symptom
- User fills form but nothing happens
- No confirmation message
- No lead in Airtable

### Diagnosis

**Step 1: Check Form Submission**
1. Fill out the form again
2. Check browser console (F12) for JavaScript errors
3. Check network tab to see if POST request was sent

**Step 2: Check Webhook URL**
1. If using custom form, verify Make.com webhook URL is correct
2. In Make.com scenario, click "Webhook" module
3. Copy the webhook URL
4. Verify it's configured in your Next.js `.env.local` or form action

**Step 3: Check Make.com Webhook**
1. In Make.com, click Webhook module
2. Click "List of webhooks"
3. Does a webhook exist?
   - YES → Go to Step 4
   - NO → Create new webhook

**Step 4: Test Webhook Manually**
1. Copy Make.com webhook URL
2. Use curl or Postman to POST data:
   ```bash
   curl -X POST https://hook.make.com/... \
     -H "Content-Type: application/json" \
     -d '{"name":"John","email":"john@test.com","company":"Test","message":"Test lead"}'
   ```
3. Check Make.com execution history for this request

### Solutions

**If form isn't sending POST request:**
```
1. Check form HTML/JavaScript for syntax errors
2. Verify form action URL is correct
3. Check CORS settings (if cross-domain)
4. Test in different browser
```

**If webhook URL is wrong:**
```
1. In Make.com scenario, click Webhook module
2. Copy the full webhook URL (copy icon)
3. Paste into form configuration
4. Test form submission again
```

**If Make.com webhook doesn't exist:**
```
1. Click "+" to add new module
2. Search "Webhooks" → Custom Webhook
3. Click "Save"
4. Copy the webhook URL that appears
5. Configure form to POST to this URL
```

### Verification

Form is working when:
- ✅ User submits form and sees success message
- ✅ Make.com execution history shows recent run
- ✅ All modules execute (no red Xs)

---

## Issue 2: OpenAI Scoring Not Working

### Symptom
- Make.com receives form submission
- OpenAI module shows error or returns empty response
- No score assigned to lead

### Diagnosis

**Step 1: Check OpenAI API Key**
1. Make.com → Connections
2. Find "OpenAI - Lead Scoring"
3. Click it — does it open without error?
   - YES → Key is valid, go to Step 2
   - NO → Key needs updating

**Step 2: Check OpenAI Account Balance**
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Check "Billing" → "Credit balance"
3. Do you have credits remaining?
   - YES → Go to Step 3
   - NO → Add payment method

**Step 3: Check Prompt Format**
1. In Make.com, click OpenAI module
2. Verify system prompt includes JSON structure requirement
3. Verify user prompt includes lead data: {{name}}, {{company}}, {{message}}
4. Click "Test" to see output

### Solutions

**If API key is invalid:**
```
1. Go to openai.com → API Keys
2. Create new secret key
3. Copy it
4. In Make.com, update "OpenAI - Lead Scoring" credentials
5. Paste new key
6. Click "Save"
```

**If no credits:**
```
1. Go to openai.com → Billing
2. Click "Set up paid account"
3. Add payment method
4. Set usage limit (e.g., $50/month)
5. Wait 5 minutes for API to process
6. Test again
```

**If response is malformed (not JSON):**
```
1. Edit system prompt to emphasize: "MUST return ONLY valid JSON"
2. Add example: {"score": 8, "category": "Hot", "reason": "..."}
3. Reduce temperature to 0.3 (less creative)
4. Test again
```

**If OpenAI returns 401 error:**
```
1. Verify API key hasn't been revoked
2. Check it's your SECRET key, not public
3. Regenerate and update in Make.com
```

### Verification

OpenAI is working when:
- ✅ Module executes without error (green checkmark)
- ✅ Output shows JSON with score, category, reason
- ✅ Score is 1-10, category is Hot/Warm/Cold

---

## Issue 3: JSON Parser Failing

### Symptom
- OpenAI returns JSON successfully
- JSON Parser module shows error
- "Invalid JSON" error message

### Diagnosis

**Step 1: Check OpenAI Output**
1. Click OpenAI module
2. In execution history, check the actual output
3. Does it include markdown backticks? (```json``` ... ```)?
   - YES → OpenAI is adding markdown, go to Step 2
   - NO → JSON is clean, go to Step 3

**Step 2: Clean Up OpenAI Prompt**
1. Edit OpenAI system prompt
2. Add: "Never use markdown backticks or formatting"
3. Simplify to: "Return ONLY valid JSON with no extra text"
4. Test OpenAI module again

**Step 3: Check JSON Parser Configuration**
1. Click JSON Parser module
2. Input field should be: `{{1.choices[0].message.content}}`
3. Verify path is correct (click dynamic field selector)
4. Test with known good JSON

**Step 4: Add JSON Cleanup**
1. Before JSON Parser, add text formatter
2. Formula: `{{replace(replace(1.choices[0].message.content;"```json";"");"```";"") }}`
3. This removes markdown backticks if present
4. Pass cleaned output to JSON Parser

### Solutions

**If OpenAI response has markdown:**
```
Add cleanup step before JSON Parser:
{{trim(replace(replace(1.choices[0].message.content;"```json";"");"```";""))}}
```

**If JSON structure is invalid:**
```
1. Check OpenAI output manually
2. Paste into jsonlinter.com to validate
3. If invalid, adjust OpenAI prompt to enforce structure
4. Add example to system prompt showing exact format
```

**If JSON Parser can't find field:**
```
1. In JSON Parser, click "dynamic content" icon
2. Select the correct output field from OpenAI module
3. Verify path: {{1.choices[0].message.content}}
```

### Verification

JSON parsing is working when:
- ✅ JSON Parser module executes without error
- ✅ Output shows parsed fields: score, category, reason
- ✅ Score is number (not string)
- ✅ Category is exactly "Hot", "Warm", or "Cold"

---

## Issue 4: Leads Not Saving to Airtable

### Symptom
- OpenAI scores successfully
- Airtable module shows error or skips
- No lead appears in Airtable base

### Diagnosis

**Step 1: Check Airtable Credentials**
1. Make.com → Connections
2. Find "Airtable - Lead Scoring"
3. Can you click it without error?
   - YES → Credentials valid, go to Step 2
   - NO → Token expired, needs update

**Step 2: Check Base & Table**
1. Click Airtable module
2. Does "Base" dropdown show your base?
   - YES → Go to Step 3
   - NO → Click refresh icon, or re-authenticate

**Step 3: Check Field Names**
1. In Airtable, open "Leads" table
2. Click "+" to view all field names
3. Verify spelling matches Make.com configuration:
   - `Email` (not `email` or `EMAIL`)
   - `Score (1-10)` (exact name with parentheses)
   - Etc.

**Step 4: Check Field Types**
1. In Airtable, click field header → "Edit field"
2. Verify type matches data being sent:
   - Score should be "Number" (not Text)
   - Category should be "Single Select" with options: Hot, Warm, Cold
   - Status should be "Single Select" with options: New, Replied, Qualified, Lost

### Solutions

**If Airtable credentials invalid:**
```
1. Go to Airtable Settings → Tokens
2. Create new Personal Access Token
3. Copy token
4. In Make.com, update credentials
5. Paste new token
6. Click "Save"
```

**If base/table doesn't appear in dropdown:**
```
1. Click refresh icon next to Base selector
2. If still doesn't appear:
   - Verify you have access to base in Airtable
   - Re-authenticate: Click credentials → "Re-authenticate"
3. Try again
```

**If field name is wrong:**
```
1. In Make.com module, click field name
2. Delete current name
3. Click dynamic content icon
4. Select from available fields (must match Airtable exactly)
5. Save
```

**If score comes through as text "8" instead of number 8:**
```
In Make.com, use tonumber() function:
Score: {{tonumber(2.score)}}
```

### Verification

Airtable is working when:
- ✅ Airtable module executes (green checkmark)
- ✅ New record appears in Airtable table
- ✅ All fields populated correctly
- ✅ Score appears as number, not text

---

## Issue 5: Confirmation Email Not Sending

### Symptom
- Lead saved to Airtable
- Resend module shows error or skips
- No confirmation email received

### Diagnosis

**Step 1: Check Resend Credentials**
1. Make.com → Connections
2. Find "Resend Email API"
3. Click it — valid?
   - YES → Go to Step 2
   - NO → Update API key

**Step 2: Check Sender Email**
1. In Resend module, check "From" field
2. Is it a verified domain email?
3. Go to resend.com → Domains
4. Is your domain verified?
   - YES → Go to Step 3
   - NO → Add and verify domain first

**Step 3: Check Recipient Email**
1. In Resend module, check "To" field
2. Is it: `{{email}}` (dynamic from form)?
3. Test with known good email: `test@gmail.com`

**Step 4: Check Email Content**
1. Does email have subject and body?
2. Is HTML formatted correctly?
3. Any special characters that need escaping?

### Solutions

**If Resend API key invalid:**
```
1. Go to resend.com → API Keys
2. Create new key (if old one is invalid)
3. Copy key
4. In Make.com, update credentials
5. Click "Save"
```

**If sender domain not verified:**
```
1. Go to resend.com → Domains
2. Click "Add Domain"
3. Follow verification steps (add DNS records)
4. Wait up to 24 hours for verification
5. Use verified email as "From" address
```

**If recipient email is invalid:**
```
1. Check form validation (should require valid email)
2. Test with known email: {{test@gmail.com}}
3. Verify recipient email format: {{email}}
4. If lead email is "john@" (incomplete), form validation failed
```

**If email formatting is broken:**
```
1. In Resend module, test with simple HTML first
2. Verify no unclosed tags
3. Use only inline CSS (no <style> tags)
4. Test in Resend dashboard preview
```

### Verification

Email is working when:
- ✅ Resend module executes (green checkmark)
- ✅ Email arrives in inbox within 5 minutes
- ✅ Email has correct recipient, subject, content
- ✅ All links in email are clickable

---

## Issue 6: Hot Leads Not Alerting in Slack

### Symptom
- Hot lead is submitted
- Slack module skipped or shows error
- No Slack message in #leads channel

### Diagnosis

**Step 1: Check Slack Webhook**
1. In Slack module, verify Webhook URL is configured
2. Go to your Slack workspace
3. Settings → Integrations → Incoming Webhooks
4. Does a webhook exist for #leads?
   - YES → Go to Step 2
   - NO → Create new webhook

**Step 2: Check Conditional Logic**
1. Before Slack module, check IF condition
2. Should be: `{{2.category}} = "Hot"`
3. Is this checking the correct field?
4. Test with known hot lead

**Step 3: Check Channel**
1. In Slack module, verify channel is `#leads`
2. Does channel exist in workspace?
3. Is bot/webhook allowed to post there?

### Solutions

**If webhook is missing/expired:**
```
1. Go to Slack workspace → Settings → Integrations
2. Click "Incoming Webhooks"
3. Create new webhook
4. Select channel: #leads
5. Copy webhook URL
6. In Make.com, update webhook URL in credentials
7. Test again
```

**If conditional logic is wrong:**
```
1. Click IF module before Slack
2. Verify condition: {{2.category}} = "Hot"
3. If category field name is different, update it
4. Test with lead that should score as Hot
```

**If webhook returns 404:**
```
1. Webhook URL is invalid or expired
2. Regenerate new webhook in Slack
3. Update URL in Make.com
```

### Verification

Slack is working when:
- ✅ Hot lead submitted
- ✅ Message appears in #leads within 1 minute
- ✅ Message includes lead name, company, score

---

## Issue 7: Performance Issues (Slow Processing)

### Symptom
- Lead takes 20+ seconds to process
- User waiting for confirmation
- Multiple API calls seem slow

### Diagnosis

**Step 1: Check Execution History**
1. Look at recent executions
2. How long is each module?
3. Which one is slowest?

Typical times:
- OpenAI: 3-5 seconds
- Airtable: 1-2 seconds
- Resend: 2-3 seconds
- Slack: 1 second
- Total: 7-11 seconds (acceptable)

**Step 2: Check OpenAI Model**
1. Should be using gpt-3.5-turbo (fastest)
2. If using gpt-4, that's much slower
3. Reduce max_tokens if set high

**Step 3: Check for Unnecessary Modules**
1. Do you have duplicate API calls?
2. Are any modules running that shouldn't?

### Solutions

**If OpenAI is slow:**
```
1. Verify model is gpt-3.5-turbo (not gpt-4)
2. Reduce max_tokens to 150 (was 200)
3. Reduce temperature to 0.1 (more deterministic)
```

**If Airtable/Resend are slow:**
```
1. Check if Airtable/Resend is having outages
2. Look at status pages:
   - airtable.com/status
   - resend.com/status
3. If outage, wait or use fallback
```

**If you have duplicate modules:**
```
1. Delete any unnecessary modules
2. Keep only: Webhook → OpenAI → JSON Parser → Airtable → Resend → Slack
3. No duplicates of any module
```

---

## Issue 8: Same Lead Submitted Twice

### Symptom
- User submits form once
- Two leads appear in Airtable
- Two emails sent

### Diagnosis

**Step 1: Check Form Submission**
1. Did user click submit twice?
2. Did form prevent double-submit?
3. Did webhook receive request twice?

**Step 2: Check Make.com Execution**
1. Look at execution history
2. Are there two executions at same timestamp?
   - YES → Form sent twice
   - NO → Make.com triggered twice, go to Step 3

**Step 3: Check Webhook Triggers**
1. In Webhook module, click "List of webhooks"
2. Are multiple webhooks set up?
   - YES → Disable extra webhooks
   - NO → Check Make.com polling settings

### Solutions

**If form allows double-submit:**
```
Add JavaScript to form:
button.disabled = true;
This prevents clicking twice
```

**If Make.com executed twice:**
```
1. In Make.com, check execution history more carefully
2. Are executions 1 second apart?
3. If yes, form submitted twice
4. Check form client-side validation
```

**If multiple webhooks exist:**
```
1. Go to Make.com scenario
2. Click Webhook module → "List of webhooks"
3. Delete any duplicates
4. Keep only one active webhook
```

---

## General Maintenance

### Daily
- [ ] Check Make.com execution history for errors
- [ ] Verify leads appear in Airtable
- [ ] Spot-check email confirmations

### Weekly
- [ ] Review OpenAI scoring accuracy
- [ ] Check API usage/costs
- [ ] Verify email delivery rate
- [ ] Test with new lead submission

### Monthly
- [ ] Adjust OpenAI prompt based on accuracy feedback
- [ ] Update email templates
- [ ] Audit Airtable for data quality
- [ ] Check API credentials haven't expired

---

## Still Not Working?

1. **Check Make.com execution history** for error details
2. **Enable debug logging** in Make.com
3. **Test each module independently** with sample data
4. **Check API status pages** for outages
5. **Verify all credentials** are current
6. **Try fresh test** with new form submission

---

**99% of issues are API-related.** Check credentials first!

Good luck! 🚀
