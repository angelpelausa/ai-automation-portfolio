# Troubleshooting Guide: AI Support Email Triager

---

## Issue 1: Gmail Not Detecting New Emails

**Cause:** Gmail credentials invalid or folder not set correctly

**Fix:**
1. Make.com → Gmail module
2. Re-authenticate Gmail account
3. Verify folder is "Inbox" (not label)
4. Send test email to support address
5. Check Make.com execution history

---

## Issue 2: OpenAI Not Classifying

**Cause:** API key invalid or rate limited

**Fix:**
1. Go to openai.com → verify API balance
2. Check Make.com credentials
3. If rate limited, wait 1 hour
4. Test with simpler prompt

---

## Issue 3: Airtable Not Creating Tickets

**Cause:** Field names don't match or credentials expired

**Fix:**
1. Verify field names in Airtable are exact
2. Check Airtable token hasn't expired
3. Regenerate token in Airtable
4. Update Make.com credentials

---

## Issue 4: Jira Tickets Not Creating

**Cause:** Project key wrong or permissions missing

**Fix:**
1. Check Jira project key (should be SUPPORT or similar)
2. Verify API token is valid
3. Check issue type is "Support Ticket"
4. Ensure bot account has project access

---

## Issue 5: Slack Not Alerting

**Cause:** Webhook expired or channel wrong

**Fix:**
1. Regenerate Slack webhook in workspace settings
2. Update webhook URL in Make.com
3. Verify channel is #urgent-support
4. Test posting manually to Slack

---

## Issue 6: Email Response Not Sending

**Cause:** Resend API invalid or sender not verified

**Fix:**
1. Verify Resend API key is active
2. Check sender domain is verified
3. Test with simple plaintext email
4. Check recipient email address

---

**Emails should be classified and ticketed within 5 minutes of arriving.**

