# Troubleshooting Guide: Quote-to-Cash Pipeline

---

## Issue 1: Google Form Not Triggering

**Cause:** Form watch trigger not configured correctly

**Fix:**
1. Verify form ID is correct
2. Submit test form
3. Check n8n execution history
4. Ensure trigger is turned ON

---

## Issue 2: OpenAI Not Calculating Pricing

**Cause:** API invalid or prompt unclear

**Fix:**
1. Check OpenAI API key and balance
2. Simplify pricing prompt
3. Test with fixed prices first (no calculation)
4. Verify model is gpt-3.5-turbo

---

## Issue 3: Google Docs Quote Not Generating

**Cause:** Template ID wrong or permissions missing

**Fix:**
1. Verify Google Docs template exists
2. Share document with Google service account
3. Check template ID is correct
4. Test with manual document ID entry

---

## Issue 4: PDF Conversion Failing

**Cause:** Google Docs → PDF conversion error

**Fix:**
1. Check Google Docs module created document
2. Verify PDF converter is installed in n8n
3. Try manual PDF conversion first
4. Check file size (should be under 50MB)

---

## Issue 5: Quote Email Not Sending

**Cause:** Resend API or email configuration

**Fix:**
1. Verify Resend API key is active
2. Check recipient email from form
3. Test sender domain verification
4. Ensure email has PDF attachment

---

## Issue 6: Airtable Not Logging Transactions

**Cause:** Field names don't match or table wrong

**Fix:**
1. Verify Airtable base and table names
2. Check field names match exactly
3. Regenerate Airtable API token
4. Update n8n credentials

---

## Issue 7: Approval Wait Module Timing Out

**Cause:** Email approval not being received

**Fix:**
1. Check recipient email is correct
2. Verify approval email has "approve" keyword
3. Adjust wait timeout if needed
4. Use webhook button instead of email (faster)

---

**Quote-to-PDF-to-Approval should complete in 10-15 minutes per transaction.**

