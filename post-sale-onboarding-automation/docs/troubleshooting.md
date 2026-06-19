# Troubleshooting Guide: Post-Sale Client Onboarding Automation

Common issues, diagnostics, and solutions.

---

## Quick Diagnostic Checklist

When something breaks, go through this first:

- [ ] Is n8n workflow turned ON? (Check toggle in top right)
- [ ] Did you receive a form submission? (Check Google Sheets response sheet)
- [ ] Did n8n execute the workflow? (Check execution history in n8n)
- [ ] Which module failed? (Look for red "X" in workflow)
- [ ] What was the error message? (Click failed module → see error details)

---

## Issue 1: Form Submission Not Triggering Workflow

### Symptom
- Client fills out form
- No response in n8n
- No Trello board created
- No calendar event scheduled

### Diagnosis

**Step 1: Check n8n Workflow Status**
1. Go to your n8n workflow
2. Look at top right — is the toggle BLUE (ON) or GRAY (OFF)?
3. If OFF, toggle it ON

**Step 2: Check Google Forms Integration**
1. Open your Google Form
2. Go to Responses → Check Google Sheets
3. Is the form submission appearing in the sheet?
   - YES → Go to Step 3
   - NO → Problem is with form/Google, not n8n

**Step 3: Test Workflow Manually**
1. In n8n, click "Test" button (top right)
2. Add test data to Module 1 (Google Forms watch)
3. Click "Execute Workflow"
4. Watch it run — do modules execute?
5. Look for errors (red modules)

### Solutions

**If workflow is OFF:**
```
Click the toggle in top right to turn ON
```

**If form responses aren't appearing in Google Sheets:**
```
1. Open your Google Form
2. Click "Responses" tab
3. Click the Google Sheets icon (📊)
4. If a sheet isn't created, click to create one
5. Now form submissions should appear
```

**If Google Forms watch module isn't finding form:**
```
1. In n8n, go to Module 1 (Google Forms watch)
2. Click the "Form ID" dropdown
3. Select your form from the list
4. Click "Save"
5. Test again
```

**If credentials are invalid:**
```
1. Go to "Credentials" (left sidebar)
2. Find "Google Workspace - Onboarding"
3. Click the pencil icon to edit
4. Re-upload your Google Service Account JSON file
5. Click "Save"
6. Go back to workflow and test again
```

### Verification

Form is working when:
- ✅ Client submits form
- ✅ Response appears in Google Sheets within 1 minute
- ✅ n8n execution history shows recent run

---

## Issue 2: Trello Board Not Creating

### Symptom
- Form submitted successfully
- n8n receives response
- Trello module shows error or doesn't create board
- No Trello board appears in your workspace

### Diagnosis

**Step 1: Check Trello Credentials**
1. n8n left sidebar → Credentials
2. Find "Trello API"
3. Try to click on it — does it open without error?
   - YES → Credentials are valid, go to Step 2
   - NO → Credentials need updating

**Step 2: Check Board ID**
1. Open your Trello board in browser
2. Look at URL: `trello.com/b/[BOARD_ID]/...`
3. Copy the BOARD_ID
4. Go to n8n Module 3 (Trello - Create Card)
5. Paste the correct Board ID
6. Click "Save"

**Step 3: Check Module Configuration**
1. Click Module 3 (Trello - Create Card)
2. Verify:
   - Credentials: "Trello API" selected
   - Board: Your board appears in dropdown
   - List: One of your board's lists is selected
3. If Board doesn't appear in dropdown:
   - Click refresh icon next to Board field
   - If still doesn't appear, check Step 1 (credentials)

### Solutions

**If Trello API credentials are invalid:**
```
1. Go to trello.com/app-key
2. Copy your API Key and Token
3. In n8n, edit "Trello API" credentials
4. Paste Key and Token
5. Click "Save"
```

**If Board ID is wrong:**
```
1. Open your Trello board: trello.com/b/[THIS_IS_BOARD_ID]/...
2. Copy that ID
3. In n8n Module 3, paste into Board ID field
4. Click "Save"
5. Test workflow again
```

**If "Invalid list" error appears:**
```
1. Click Module 3
2. Delete the current List selection
3. Click the List dropdown
4. Select the correct list name
5. Click "Save"
```

**If Trello API returns 401 error:**
```
1. Your token may have expired
2. Go to trello.com/app-key
3. Click "Token" link to generate new token
4. Copy new token
5. Update credentials in n8n
6. Test workflow again
```

### Verification

Trello is working when:
- ✅ After form submission, Trello board shows 3 new cards
- ✅ Cards are in correct lists (Overview, Team, Timeline)
- ✅ Card descriptions contain form data

---

## Issue 3: Calendar Event Not Creating

### Symptom
- Form submitted
- Trello cards appear
- No Google Calendar event created
- Client doesn't receive calendar invite

### Diagnosis

**Step 1: Check Google Calendar Credentials**
1. n8n → Credentials
2. Find "Google Workspace - Onboarding"
3. Click to verify it exists and is valid

**Step 2: Check Calendar Selection**
1. n8n Module 5 (Google Calendar - Create Event)
2. Click "Calendar" dropdown
3. Does your calendar appear?
   - YES → Go to Step 3
   - NO → Calendar isn't shared with service account

**Step 3: Check Date Format**
1. Check Module 5 settings
2. Start Date field shows: `{{$node["Module 1"].json.responses.start_date}}`
3. Is the date format correct (YYYY-MM-DD)?
4. Click Test to see what value is being passed

**Step 4: Check Attendees**
1. Module 5 attendees field should list:
   - `{{$node["Module 1"].json.responses.email}}` (client)
   - `your-email@company.com` (your email)
2. Are both emails present and valid?

### Solutions

**If calendar isn't appearing in dropdown:**
```
1. Go to Google Calendar
2. Share calendar with service account email (from deployment.md)
3. Role: "Editor"
4. Wait 5 minutes for permissions to sync
5. In n8n, click refresh icon next to Calendar dropdown
6. Calendar should now appear
```

**If date is invalid:**
```
1. Check form responses in Google Sheets
2. What format is the date in?
3. If it's "July 1, 2026", it won't work
4. Either:
   a) Edit form to use date picker (auto-formats correctly)
   b) In n8n, add a formatter to convert date to YYYY-MM-DD
```

**If attendees aren't getting invites:**
```
1. Module 5 - Google Calendar
2. Attendees field: {{email1@company.com}}, {{email2@company.com}}
3. Make sure emails are separated by comma + space
4. Test with valid emails
```

**If timezone is wrong on event:**
```
1. Module 5 timezone field
2. Set to respondent's timezone (not your own)
3. Example: if they selected "EST", use "America/New_York"
4. Map form timezone values to proper timezone codes
```

### Verification

Calendar is working when:
- ✅ After form submission, event appears in Google Calendar
- ✅ Event is on the correct date/time
- ✅ All attendees are listed
- ✅ Google Meet link is generated (if enabled)

---

## Issue 4: Confirmation Email Not Sending

### Symptom
- Form submitted
- Trello board created
- Calendar event created
- Client never receives confirmation email
- No email in spam folder

### Diagnosis

**Step 1: Check Resend Credentials**
1. n8n → Credentials
2. Find "Resend Email API"
3. Does it exist and is valid?

**Step 2: Check Email Configuration**
1. n8n Module 6 (Resend - Send Email)
2. Verify:
   - To: `{{$node["Module 1"].json.responses.email}}`
   - From: `onboarding@yourdomain.com`
   - Subject: Is filled in
   - Body: Has content

**Step 3: Check Execution History**
1. Click "Execution History" (bottom)
2. Find the last run
3. Click Module 6 (Resend - Send Email)
4. Does it show "Sent successfully" or an error?

### Solutions

**If Resend credentials are invalid:**
```
1. Go to resend.com → API Keys
2. Create new API key if needed
3. Copy the key
4. In n8n, update "Resend Email API" credentials
5. Paste new key
6. Click "Save"
```

**If sender email isn't verified:**
```
1. Go to resend.com → Domains
2. Verify your domain (follow steps)
3. Or use Resend's default sender: onboarding@resend.dev
4. Update Module 6 "From" field with verified email
5. Test again
```

**If recipient email is invalid:**
```
1. Check form response in Google Sheets
2. Is the email field correct?
3. Test with a known good email address
4. If form email is wrong, client entered it incorrectly
   → They may not receive confirmation
```

**If email is going to spam:**
```
1. Add SPF/DKIM records for your domain (Resend dashboard shows how)
2. Use a more professional subject line (avoid "Unsubscribe" etc.)
3. Include unsubscribe link or footer text
4. In Gmail, mark email as "Not spam" to train filters
```

**If Resend API returns 401:**
```
1. Your API key may have expired or been revoked
2. Go to resend.com → API Keys
3. Generate a new key
4. Update n8n credentials
5. Test again
```

### Verification

Email is working when:
- ✅ Client receives confirmation email within 5 minutes
- ✅ Email has project details, Trello link, calendar invite
- ✅ Links in email are clickable and work

---

## Issue 5: Slack Notification Not Posting

### Symptom
- Everything else works (form, Trello, calendar, email)
- Slack message never appears in #new-projects channel
- Team doesn't know about new project

### Diagnosis

**Step 1: Check Slack Webhook**
1. n8n → Credentials
2. Look for Slack connection
3. Does it exist?
   - YES → Go to Step 2
   - NO → You haven't configured Slack yet (optional, not required)

**Step 2: Check Channel**
1. n8n Module 7 (Slack - Send Message)
2. Is correct channel selected (#new-projects)?
3. Does the channel exist in your Slack workspace?

**Step 3: Check Slack App Permissions**
1. Go to your Slack workspace
2. Go to Apps → Settings → Installed Apps
3. Find the n8n bot
4. Check permissions: "Send messages" enabled?

### Solutions

**If Slack hasn't been configured:**
```
This is optional — you can skip Slack if you don't want it.
To enable:
1. See deployment.md Step 5.5
2. Add Slack webhook credentials
3. Add Module 7 to your workflow
```

**If Slack module is showing errors:**
```
1. Check that bot has permission to post in #new-projects
2. Try posting to #general first (public channel)
3. If that works, your Slack credentials are valid
4. Problem is likely channel permissions
```

**If webhook is expired:**
```
1. Go to your Slack workspace Apps settings
2. Remove the old webhook
3. Create a new one in n8n (Credentials → Slack)
4. Test posting a message
```

### Verification

Slack is working when:
- ✅ After form submission, message appears in #new-projects
- ✅ Message contains project name, client, dates

---

## Issue 6: Workflow Runs Slowly

### Symptom
- Workflow executes but takes 30+ seconds
- Client has to wait a long time for confirmation
- n8n seems sluggish

### Diagnosis

**Step 1: Check Execution History**
1. Look at Execution History
2. How long does each module take?
3. Which module is slowest?

Module typical times:
- Google Forms: 1-2 sec
- Trello: 2-3 sec
- Google Calendar: 2-3 sec
- Resend: 1-2 sec
- Slack: 1 sec

**Step 2: Check n8n Logs**
1. At bottom of workflow, check logs
2. Do you see "Waiting for API response" messages?

### Solutions

**If Google Calendar is slow:**
```
1. Check your Google Calendar isn't overloaded (1000+ events)
2. Verify Google Workspace quota isn't exceeded
3. Try disabling Google Meet link generation (faster)
```

**If Trello is slow:**
```
1. Check Trello workspace isn't huge (10,000+ cards)
2. Verify API token isn't rate-limited
3. Reduce number of Trello cards created (currently 3)
```

**If Resend is slow:**
```
1. Check if Resend is experiencing outages (status.resend.com)
2. Verify API key is active
3. Simplify email template (fewer images, plain text)
```

**General optimization:**
```
1. Remove unnecessary modules (e.g., if you don't use Slack)
2. Combine multiple API calls if possible
3. Run modules in parallel instead of sequence (if possible)
```

### Verification

Performance is good when:
- ✅ Entire workflow completes in 5-10 seconds
- ✅ Client receives email within 30 seconds of submitting form

---

## Issue 7: Duplicate Trello Cards or Calendar Events

### Symptom
- Form submitted once
- But Trello board has duplicate cards
- Or calendar event appears twice

### Diagnosis

**Step 1: Check Form Settings**
1. Go to your Google Form
2. Click Settings (gear icon)
3. Is "Edit after submit" enabled?
   - YES → This allows respondents to re-submit, creating duplicates
   - NO → Problem is elsewhere

**Step 2: Check n8n Trigger**
1. Module 1 (Google Forms watch)
2. Is polling interval set correctly? (default: every 5 minutes)
3. Could n8n have polled twice in quick succession?

**Step 3: Check for Multiple Workflows**
1. In n8n, do you have multiple workflows that listen to the same form?
2. Are both turned ON?

### Solutions

**If form allows re-editing:**
```
1. Go to Google Form → Settings
2. Turn OFF "Edit after submit"
3. Now each person can only submit once
4. Existing responses won't create new duplicates
```

**If n8n is executing twice:**
```
1. Check Execution History
2. Are there duplicate executions at the same timestamp?
3. If yes, reload n8n page (browser cache issue)
4. Turn workflow OFF and ON again
```

**If you have multiple workflows:**
```
1. Go to Workflows
2. Turn OFF any old/test workflows
3. Keep only one workflow turned ON
```

**To clean up existing duplicates:**
```
Trello: Delete duplicate cards manually
Google Calendar: Delete duplicate events manually
No automated cleanup available
```

### Verification

No duplicates when:
- ✅ Form submitted once
- ✅ Exactly 3 Trello cards created
- ✅ Exactly 1 calendar event created

---

## Issue 8: Wrong Data in Trello/Calendar/Email

### Symptom
- Trello card shows wrong client name
- Calendar event on wrong date
- Email has missing information
- Form data isn't being captured correctly

### Diagnosis

**Step 1: Check Form Response**
1. Go to Google Sheets (form responses sheet)
2. Is the form data correct there?
   - YES → Problem is in n8n (data mapping)
   - NO → Problem is in the form itself

**Step 2: Check n8n Module Mapping**
1. Click the module that's showing wrong data
2. Look at the field mappings
3. Are they pointing to the correct form fields?

**Example: Trello card name**
```
Should be: {{$node["Module 1"].json.responses.company}}
Wrong:     {{$node["Module 1"].json.responses.email}} (would show email, not company name)
```

### Solutions

**If form field is named wrong:**
```
1. Go to your Google Form
2. Edit the question text (the label)
3. Make sure question titles match documentation
4. Re-test submission
```

**If n8n mapping is wrong:**
```
1. Go to the module with wrong data
2. Find the field that's incorrect
3. Click the field to edit it
4. Click the dynamic field selector (bottom of text box)
5. Select the CORRECT form field
6. Click "Save"
7. Test again
```

**If field doesn't appear in dropdown:**
```
1. The form field might not exist
2. Check your form has that question
3. Or field name might be different
4. Go back to Module 1, click it, and see what fields are available
5. Use the correct field name
```

### Verification

Data is correct when:
- ✅ Trello card name matches client company name
- ✅ Calendar event date matches submitted start date
- ✅ Email recipient is the client's email address
- ✅ Email body contains all correct information

---

## Issue 9: Workflow Stops Without Error

### Symptom
- Workflow starts executing
- Partway through, it stops
- No error message shown
- Just... stops

### Diagnosis

**Step 1: Check Execution History**
1. Click "Execution History"
2. Find the incomplete execution
3. Does it show "Completed" or "Error"?
   - Completed → Workflow finished (check if data was created)
   - Error → Look for which module shows red X

**Step 2: Check for API Rate Limits**
1. Look at execution timestamps
2. Did you submit 20 forms in 1 minute?
3. Some APIs have rate limits (Google, Trello, Resend)

**Step 3: Check API Quota**
1. Go to Google Cloud Console → Quotas
2. Have you exceeded daily API quota?
3. Check Trello API status (developer.atlassian.com status)

### Solutions

**If API is rate-limited:**
```
1. Wait 1 hour before submitting more forms
2. Upgrade your API plan (higher quota)
3. Spread out form submissions (don't do 20 in 1 minute)
```

**If API quota is exceeded:**
```
1. Wait until next day (quotas reset)
2. Or upgrade your plan
3. Or split workflow into smaller steps
```

**If n8n crashed:**
```
1. Restart n8n instance
2. Check n8n logs for system errors
3. Increase n8n memory if running in Docker
```

### Verification

Workflow completes successfully when:
- ✅ Execution History shows "Completed"
- ✅ All modules have green checkmarks
- ✅ Data appears in Trello, Calendar, Email

---

## General Maintenance Tips

### Daily
- [ ] Check n8n Execution History for errors
- [ ] Verify form submissions are being processed
- [ ] Spot-check Trello boards and calendar events for accuracy

### Weekly
- [ ] Review failed executions (if any)
- [ ] Check API credentials haven't expired
- [ ] Verify team is receiving Slack notifications

### Monthly
- [ ] Review form responses for patterns
- [ ] Check API usage/cost in each platform
- [ ] Update documentation if processes change
- [ ] Test workflow end-to-end with fresh form submission

---

## Emergency Contacts & Resources

If you're stuck and this guide doesn't help:

**n8n Support:**
- Documentation: https://docs.n8n.io/
- Community Forum: https://community.n8n.io/

**Google Workspace APIs:**
- Google Cloud Console: https://console.cloud.google.com/
- API Documentation: https://developers.google.com/workspace/apis

**Trello API:**
- Trello Developer: https://trello.com/app-key
- API Docs: https://developer.atlassian.com/cloud/trello/

**Resend Email:**
- Dashboard: https://resend.com/
- Docs: https://resend.com/docs

**Slack API:**
- Slack Apps: https://api.slack.com/

---

## Still Not Working?

If you've gone through all the steps and the issue persists:

1. **Document the exact error message** (copy/paste from n8n)
2. **Screenshot the failing module** (show the configuration)
3. **Note the timestamp** of when it failed
4. **Check API status pages** for outages
5. **Try a fresh test** with a new form submission
6. **Review credentials** — re-enter them from scratch

Most issues are credential-related. When in doubt, regenerate and update your API keys.

---

**You've got this!** 99% of automation issues have simple fixes. When something breaks, it's almost always one of the issues above.

Good luck! 🚀
