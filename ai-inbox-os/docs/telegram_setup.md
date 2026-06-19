# TELEGRAM BOT SETUP GUIDE

How to create and configure TashBot for AI Inbox OS

---

## QUICK START (5 MINUTES)

1. Open Telegram
2. Search for **@BotFather**
3. Send `/newbot`
4. Follow the steps below
5. Get your Chat ID
6. Add to Make.com

---

## STEP-BY-STEP

### Step 1: Create Bot with BotFather

1. **Open Telegram** (mobile or web)

2. **Search for @BotFather**
   - Tap search icon
   - Type "BotFather"
   - Select the one with blue checkmark

3. **Send `/newbot`**
   - Type `/newbot` and send

4. **Choose a name**
   - BotFather asks: "How do I call your new bot?"
   - Type: **TashBot**
   - (or any name you prefer)

5. **Choose a username**
   - BotFather asks: "Choose a username for your new bot"
   - Type: **TashBot_yourname**
   - Requirements:
     - Must be unique (can't be taken)
     - Must end with "bot"
     - Replace "yourname" with your actual name or initials
   - Examples: `TashBot_angel`, `TashBot_ai`, `TashBot_2024`

6. **Copy your Bot Token**
   - BotFather responds with:
     ```
     Done! Congratulations on your new bot. You will find it at 
     t.me/YourBotUsername. You can now add a description, about 
     section and profile picture for your bot, see /help for a 
     list of commands. 
     
     Use this token to access the HTTP API:
     1234567890:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijk
     ```
   - **COPY THIS TOKEN** - You'll need it for Make.com
   - Format: Numbers:Letters
   - Example: `123456:ABC-DEF...`

7. **Save the token somewhere safe**
   - Write it in a notepad or password manager
   - Don't share it with anyone
   - If compromised, you can regenerate in BotFather

---

### Step 2: Get Your Chat ID

You need this so TashBot knows where to send messages.

#### Option A: Using Command Line (Recommended)

1. **In terminal, run:**
   ```bash
   curl https://api.telegram.org/bot{YOUR_BOT_TOKEN}/getUpdates
   ```
   Replace `{YOUR_BOT_TOKEN}` with your actual token

2. **Message TashBot first**
   - Open Telegram
   - Search for your bot (by username)
   - Send it a message (just type "hi")

3. **Run the curl command again**
   - Look for this in the response:
     ```json
     "chat": {
       "id": 1234567890,
       "first_name": "Your Name",
       ...
     }
   ```
   - The number is your **Chat ID**: `1234567890`

4. **Save this Chat ID**
   - You'll need it for Make.com

#### Option B: Using Telegram Bot (If curl doesn't work)

1. **Search for @userinfobot**
2. **Send it any message**
3. **It replies with your Chat ID**
4. **Copy the ID number**

---

### Step 3: Verify Bot Works

1. **Search for your bot** in Telegram (by username)
2. **Send it a test message** ("hello")
3. **Bot should be responsive** (might not reply, but it's listening)

If this fails, check:
- Bot username is correct
- Token is correct
- Bot hasn't been blocked

---

## ADD TO MAKE.COM

Once you have **Bot Token** and **Chat ID**:

1. **In Make.com Telegram module:**
   - Paste Bot Token in authentication field
   - Paste Chat ID in "Chat ID" field

2. **Test send a message**
   - Should arrive in your Telegram

---

## BOT COMMANDS

### View Bot Info

Send to BotFather:
```
/mybots
```

Shows all your bots. Select TashBot to:
- View token (click "API Token")
- Edit name, description
- Change settings
- Delete bot (if needed)

### Set Bot Description

Send to BotFather:
```
/mybots → Select TashBot → Edit description
```

Suggested description:
```
Email Intelligence Assistant
Sends daily briefings and real-time email alerts
Part of AI Inbox OS
```

### Set Bot Commands (Optional)

Send to BotFather:
```
/mybots → Select TashBot → Edit commands
```

Suggested commands:
```
help - Show help information
status - Check system status
```

---

## EXAMPLE MESSAGES FROM TASHBOT

### Daily Briefing (8 AM)

```
☀️ Good morning. Here's your daily briefing for yesterday.

📥 INBOX SUMMARY
Received 24 emails with mixed priorities. Main categories: Finance (3), 
Travel (1), System notifications (2), and business correspondence (18).

⚠️ NEEDS ATTENTION
2 high-urgency finance items: outstanding $1500 payment due immediately 
and $1200 invoice requiring review. 1 account setup pending on iPhone.

💡 OPPORTUNITIES
2 concurrent project opportunities totaling $30,000 in potential revenue 
with near-term kickoff timelines.

💰 FINANCE TRACKER
Total financial value: $2,700 received. 2 invoices pending payment 
processing. 1 overdue payment reminder for invoice #4567.

📊 WORKLOAD HEALTH
5 emails requiring your direct replies. 3 awaiting responses from 
external parties. Inbox at moderate capacity, manageable workload.

🧠 PRODUCTIVITY INSIGHT
Response time averaging 2-3 hours. Most replies sent between 3-5 PM. 
Finance emails dominating urgent queue.

✅ ACTION RECOMMENDATIONS
1) Process $1500 payment today to clear overdue invoice. 
2) Review and approve $1200 invoice from Acme. 
3) Confirm travel itinerary details and meeting schedule.

🧹 INBOX MAINTENANCE
12 old emails automatically cleaned overnight.

Ready for the day ahead?
— TashBot
```

### Real-Time Alert (Important Email)

```
📧 Leads — High Priority

John Smith
New Project Proposal

Client is following up on a project proposal that requires a budget 
breakdown by end of week. The project involves a $15,000 budget with 
a 3-week timeline.

Action: ✓ Reply needed
```

### Error Alert (System Issue)

```
⚠️ Claude Analysis Failed

From: Google Alerts
Subject: New high risk sign-in activity

Issue: Internal server error

Action: Check Make.com logs and retry manually.

— TashBot
```

### Cleanup Report (2 AM)

```
🧹 Inbox Cleanup Complete

Date: June 14, 2026
Emails cleaned: 12

Removed:
- Fly.io Team: Fly.io January '26 Newsletter
- LinkedIn: Angel, thanks for being a valued member
... and 10 more

Status: ✅ Complete

— TashBot
```

---

## TROUBLESHOOTING

### Issue: "Bot token invalid"

**Problem:** Make.com says "Authentication failed"

**Solution:**
1. Copy token again from BotFather
2. Paste WITHOUT any spaces
3. Verify it's the right format: `numbers:letters`

### Issue: "Chat ID not found"

**Problem:** TashBot doesn't send messages

**Solution:**
1. Make sure you messaged the bot first
2. Run `getUpdates` curl command again
3. Copy Chat ID exactly (it's a number)
4. No spaces or special characters

### Issue: Bot not responding in Telegram

**Problem:** Bot doesn't reply to messages

**Solution:**
1. This is normal - bot doesn't need to reply
2. It just needs to RECEIVE messages from Make.com
3. Test by sending a Telegram message from Make.com
4. It should arrive on your Telegram

### Issue: "Too many requests" error

**Problem:** Getting rate limited

**Solution:**
1. Wait a few minutes
2. Don't test too many times in a row
3. Telegram has rate limits on bot API

---

## TELEGRAM SECURITY

### Keep Your Token Secret

❌ **Don't:**
- Share token in GitHub (without `.gitignore`)
- Paste it in public forums
- Send it in unencrypted messages
- Use same token for multiple bots

✅ **Do:**
- Store in `.env` file
- Use environment variables
- Regenerate if leaked
- Use separate tokens for dev/prod

### Regenerate Token (If Leaked)

1. Open BotFather
2. Send `/mybots`
3. Select TashBot
4. Click "API Token"
5. Click "Revoke current token"
6. Generate new token
7. Update Make.com with new token

---

## CUSTOMIZE BOT

### Add Bot Profile Picture

1. Go to BotFather
2. Send `/mybots`
3. Select TashBot
4. Click "Edit bot"
5. Upload an image

Suggested images:
- Inbox icon
- AI/robot icon
- Email icon
- Your initials

### Add Bot Description

Already covered above. Example:
```
Email Intelligence Assistant for AI Inbox OS
Sends daily briefings and real-time alerts
```

### Set Bot Permissions (Optional)

1. Go to BotFather
2. `/mybots → TashBot → Edit commands`
3. Set what users can do

---

## TESTING CHECKLIST

- [ ] Bot created with BotFather
- [ ] Bot token copied
- [ ] Bot username unique
- [ ] Messaged bot at least once
- [ ] Chat ID obtained
- [ ] Token + Chat ID saved securely
- [ ] Added to Make.com
- [ ] Test message arrives in Telegram
- [ ] Profile picture set (optional)
- [ ] Description added (optional)

---

## NEXT STEPS

1. Complete bot setup
2. Add credentials to Make.com
3. Send test message from Make.com
4. Verify arrives in Telegram
5. Enable scenarios

---

**Questions?** See `deployment.md` for troubleshooting
