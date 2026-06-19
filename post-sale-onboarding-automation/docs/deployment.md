# Deployment Guide: Post-Sale Client Onboarding Automation

Complete step-by-step setup to get the automation running on your n8n instance.

---

## Prerequisites

Before starting, you'll need:

- **n8n instance** (self-hosted via Docker or cloud)
- **Google Workspace account** (Gmail, Google Forms, Google Calendar, Google Docs)
- **Trello account** and workspace access
- **Resend account** (for email sending) or Gmail SMTP
- **Slack or Discord workspace** (for team notifications, optional)
- **Text editor** for creating Google Form
- **30-45 minutes** of setup time

---

## Part 1: Setting Up Google Workspace

### Step 1.1: Enable Google APIs

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project: Click project dropdown → "New Project" → Name it "Onboarding Automation"
3. Wait for project to be created, then select it
4. Enable these APIs:
   - Go to "APIs & Services" → "Library"
   - Search for and enable: **Google Forms API**
   - Search for and enable: **Google Calendar API**
   - Search for and enable: **Google Docs API**
   - Search for and enable: **Gmail API** (for sending confirmation emails)

### Step 1.2: Create Service Account (for n8n authentication)

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "Service Account"
3. Fill in:
   - Service account name: `onboarding-automation`
   - Service account ID: (auto-filled)
   - Click "Create and Continue"
4. Grant roles:
   - Select role: `Editor` (allows all Google APIs)
   - Click "Continue"
5. Click "Create Key" → Select `JSON` format
6. **Save this JSON file securely** — you'll need it for n8n

### Step 1.3: Share Google Resources with Service Account

1. From the JSON file you just downloaded, copy the `client_email` value (looks like `onboarding-automation@...iam.gserviceaccount.com`)
2. Create a Google Form (see Form Template section below)
3. Share the form with the service account email: Click Share → Paste email → Viewer role
4. Create a Google Docs template for quotes/documents (or use existing)
5. Share the doc with service account email
6. Create a Google Calendar or use your existing personal calendar
7. Share the calendar with service account email (Editor role)

---

## Part 2: Creating the Google Form

### Step 2.1: Create Form

1. Go to [Google Forms](https://forms.google.com/)
2. Click "Create" → "Blank form"
3. Title: `Client Onboarding Intake Form`
4. Description: `Please provide your team details, timeline, and preferences for project setup.`

### Step 2.2: Add Form Fields

Create these fields in this order:

**Question 1: Contact Information**
- Type: Short answer
- Title: `Your Full Name`
- Required: Yes

**Question 2: Email**
- Type: Short answer
- Title: `Your Email Address`
- Required: Yes
- Input validation: Email format

**Question 3: Company/Project Name**
- Type: Short answer
- Title: `Company or Project Name`
- Required: Yes

**Question 4: Service Type** *(optional, adjust per your services)*
- Type: Multiple choice
- Title: `What service do you need?`
- Options:
  - Development
  - Design
  - Strategy
  - Support
- Required: Yes

**Question 5: Team Members**
- Type: Paragraph
- Title: `Team Members (list names and roles)`
- Help text: `E.g., John (PM), Sarah (Designer), etc.`
- Required: Yes

**Question 6: Project Start Date**
- Type: Date
- Title: `Preferred Project Start Date`
- Required: Yes

**Question 7: Key Deadlines**
- Type: Paragraph
- Title: `Any key deadlines or milestones?`
- Required: No

**Question 8: Timezone**
- Type: Multiple choice
- Title: `Your Timezone`
- Options: (add your relevant timezones)
  - UTC
  - EST
  - CST
  - PST
  - Other (specify)
- Required: Yes

**Question 9: Meeting Preferences**
- Type: Multiple choice
- Title: `Preferred Meeting Days`
- Options:
  - Monday–Wednesday
  - Wednesday–Friday
  - Flexible
- Required: Yes

**Question 10: Additional Notes**
- Type: Paragraph
- Title: `Any additional information or special requests?`
- Required: No

### Step 2.3: Configure Form Responses

1. Click "Responses" tab at top
2. Click Google Sheets icon (📊) to create a response sheet
3. This will auto-collect form submissions

### Step 2.4: Get Form ID

1. Click "More" (⋮) → "Move to trash" (don't actually move it, just note the URL)
2. Look at the form URL: `forms.google.com/u/0/d/{FORM_ID}/edit`
3. Copy the `FORM_ID` — you'll need this for n8n

---

## Part 3: Setting Up Trello

### Step 3.1: Create Trello Workspace & Board

1. Go to [Trello.com](https://trello.com/)
2. Create a workspace if you don't have one: Click profile → "Create Workspace"
3. Create a board: Click "Create" → "Create Board"
   - Name: `Client Projects - [Client Name]` (template name)
   - Workspace: Your workspace
4. Create these lists (columns):
   - `📋 Overview`
   - `👥 Team`
   - `📅 Timeline`
   - `📦 Deliverables`
   - `✅ Done`

### Step 3.2: Get Trello API Credentials

1. Go to [Trello Developer](https://trello.com/app-key)
2. Copy your `API Key` — save it
3. Click "Token" link → authorize and copy the `Token` — save it
4. You now have: `API_KEY` and `TOKEN`

---

## Part 4: Setting Up Resend (Email Service)

### Step 4.1: Create Resend Account

1. Go to [Resend.com](https://resend.com/)
2. Sign up with your email
3. Verify email
4. Go to "API Keys" in dashboard
5. Click "Create API Key"
6. Name it: `onboarding-automation`
7. Copy the key — save it securely
8. Configure sender email: Go to "Domains" → Add your domain or use Resend's default sender

---

## Part 5: Setting Up n8n

### Step 5.1: Access n8n

1. Open your n8n instance (self-hosted or cloud)
2. Log in with your credentials
3. Click "Workflows" → "Create new"

### Step 5.2: Add Google Credentials to n8n

1. Click "Credentials" (left sidebar)
2. Click "Create Credentials"
3. Search for "Google"
4. Select "Google OAuth2 API"
5. Click "Create"
6. In the form:
   - Use the JSON file from Step 1.2
   - Paste the entire JSON content into the credential setup
   - Click "Save"

Name it: `Google Workspace - Onboarding`

### Step 5.3: Add Trello Credentials

1. Click "Create Credentials" again
2. Search for "Trello"
3. Select "Trello"
4. Fill in:
   - API Key: (from Step 3.2)
   - API Token: (from Step 3.2)
   - Click "Save"

Name it: `Trello API`

### Step 5.4: Add Resend Credentials

1. Click "Create Credentials" again
2. Search for "Resend"
3. Select "Resend"
4. Fill in:
   - API Key: (from Step 4.1)
   - Click "Save"

Name it: `Resend Email API`

### Step 5.5: Add Slack/Discord Credentials (Optional)

1. Click "Create Credentials" again
2. Search for "Slack" or "Discord"
3. Follow the platform's OAuth flow
4. Click "Save"

---

## Part 6: Building the n8n Workflow

*This is a high-level overview. Detailed module-by-module instructions are in the API Integration Guide.*

### Step 6.1: Create Main Workflow

1. In your new workflow, create these modules in order:

**Module 1: Google Forms - Watch Form Responses**
- Trigger type: Webhook trigger
- When: Form responses received
- Select your form (from Step 2)
- Credentials: Google Workspace - Onboarding

**Module 2: Extract Form Data**
- Parse the form responses into individual fields

**Module 3: Create Trello Card**
- Board: Select from dropdown
- List: `📋 Overview`
- Card name: `Client: {{name}}`
- Credentials: Trello API

**Module 4: Add Team Members to Trello**
- Parse team list → Add as checklist or separate cards

**Module 5: Create Google Calendar Event**
- Event title: `Kickoff: {{company}}`
- Start time: {{preferred_date}}
- Attendees: {{email}}, your-email@company.com
- Description: Team details, timeline, notes
- Credentials: Google Workspace - Onboarding

**Module 6: Send Confirmation Email (Resend)**
- To: {{email}}
- Subject: `Your project setup is confirmed - {{company}}`
- Body: Confirmation with Trello link, calendar invite details
- Credentials: Resend Email API

**Module 7: Send Slack Notification** (optional)
- Channel: #new-projects
- Message: `New project: {{company}}\nTeam: {{team}}\nStart: {{date}}`

### Step 6.2: Test the Workflow

1. Click "Test" in the top right
2. Submit a test form response
3. Check that all modules execute (green checkmarks)
4. Verify:
   - Trello board created with card
   - Calendar event appears
   - Confirmation email received
   - Slack message posted

### Step 6.3: Activate Workflow

1. Click the toggle at top right to turn ON
2. Workflow is now live and listening for form submissions

---

## Part 7: Post-Setup Verification

### Checklist

- [ ] Google APIs enabled (Forms, Calendar, Docs, Gmail)
- [ ] Service account created and JSON downloaded
- [ ] Google Form created with all fields
- [ ] Trello workspace/board set up
- [ ] Trello API credentials saved
- [ ] Resend account created with API key
- [ ] n8n instance accessible
- [ ] Google credentials added to n8n
- [ ] Trello credentials added to n8n
- [ ] Resend credentials added to n8n
- [ ] n8n workflow created with all 7 modules
- [ ] Test run successful
- [ ] Workflow activated

---

## Part 8: Daily Operations

Once deployed:

1. **Client receives email** with Google Form link
2. **Client fills form** with team, timeline, preferences
3. **n8n detects submission** (within 5-10 seconds)
4. **All three happen automatically:**
   - Trello board created with team card
   - Google Calendar event scheduled with all attendees
   - Confirmation email sent with links
5. **Team notified** via Slack (optional)

**No manual setup needed** — everything is automated from form submission to project start.

---

## Troubleshooting

**Form submission not triggering workflow?**
- Check n8n workflow is turned ON
- Verify Google credentials are correctly configured
- Test with fresh form submission

**Trello card not creating?**
- Verify Trello API credentials
- Check board ID is correct
- Ensure board is shared with service account

**Calendar event not created?**
- Check Google Calendar credentials
- Verify calendar is shared with service account
- Ensure date format is correct

**Email not sending?**
- Verify Resend API key is active
- Check sender email domain is verified in Resend
- Review Resend dashboard for bounce/delivery issues

See `troubleshooting.md` for more detailed fixes.

---

## Next Steps

1. Set up monitoring: Check that form submissions trigger properly
2. Customize: Adjust form fields, Trello template, email content per your needs
3. Scale: Add more services or customize per client type
4. Document: Keep notes on changes you make

---

## Support Resources

- [n8n Documentation](https://docs.n8n.io/)
- [Google Workspace APIs](https://developers.google.com/workspace/apis)
- [Trello API](https://developer.atlassian.com/cloud/trello/)
- [Resend Documentation](https://resend.com/docs)

---

**Deployment completed!** You now have a fully automated post-sale onboarding system.
