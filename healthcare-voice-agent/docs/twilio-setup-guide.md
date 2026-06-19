# Twilio Setup Guide
## Phone Number Configuration & Call Routing

This guide covers setting up Twilio to receive inbound calls and route them to the Vapi voice agent.

---

## Table of Contents

1. [Account Setup](#account-setup)
2. [Phone Number Setup](#phone-number-setup)
3. [Webhook Configuration](#webhook-configuration)
4. [API Credentials](#api-credentials)
5. [Testing](#testing)
6. [Troubleshooting](#troubleshooting)

---

## Account Setup

### Step 1: Create Twilio Account

1. Go to https://www.twilio.com
2. Click "Sign up"
3. Enter your details:
   - Email address
   - Password
4. Click "Create account"
5. Verify your email address
6. Complete phone verification with code

### Step 2: Complete Account Information

1. Log in to Twilio Console (https://console.twilio.com)
2. Fill in account details:
   - Country
   - Primary use case: "Small Business"
   - Features needed: "Voice calls"

### Step 3: Verify Payment Method

1. Go to Account → Settings → Billing
2. Add a payment method (credit card)
3. Confirm billing information

**Note**: Twilio charges per call. Filipino phone numbers typically cost $1 USD/month + pay-as-you-go call charges.

---

## Phone Number Setup

### Option A: Purchase a New Phone Number (Recommended for New Setup)

#### Step 1: Navigate to Phone Numbers

1. Click "Phone Numbers" in the left sidebar
2. Select "Buy a number"

#### Step 2: Search for Number

1. **Country**: Select Philippines
2. **Area code/Region**: Select Naga or Camarines Sur region
3. **Capabilities**: Check "Voice"
4. Click "Search"

#### Step 3: Select and Purchase

1. Choose a number from the list
2. Click "Buy"
3. Complete the purchase
4. Confirm purchase is complete

#### Step 4: Verify Number

1. Go to "Phone Numbers" → "Manage" → "Active Numbers"
2. Verify your new number appears in the list
3. Click on the number to configure it

### Option B: Use Existing Phone Number

1. Go to "Phone Numbers" → "Manage" → "Active Numbers"
2. Find your existing number in the list
3. Click on it to configure

---

## Webhook Configuration

### Step 1: Set Webhook URL

1. In your active phone number settings
2. Scroll to "Voice & Fax" section
3. Under "A Call Comes In", select: **Webhook**
4. In the text field, enter:
   ```
   https://api.vapi.ai/twilio
   ```
5. HTTP Method: **POST**

**Important**: This URL becomes active after Vapi is configured. Do NOT test the webhook URL directly.

### Step 2: Configure Call Handling

Under "Call handling" section:
- Accept incoming calls: **Enabled**
- Timeout (seconds): 60
- Fallback URL: (leave blank)

### Step 3: Save Configuration

1. Click "Save" at the bottom of the page
2. Wait for confirmation message
3. Your number is now configured to route calls to Vapi

---

## API Credentials

### Step 1: Locate API Keys

1. Go to Account → API keys & tokens
2. You'll see two keys:
   - **Account SID**: Unique identifier for your account
   - **Auth Token**: Secret key for authentication

### Step 2: Save Credentials Securely

Create a secure note or file with:

```
Twilio Account Credentials
========================
Account SID: AC[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]
Auth Token: [xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]
Phone Number: +63[XXXXXXXXXX]
```

**SECURITY**: 
- Never share these credentials
- Never commit to version control
- Keep Auth Token private
- Rotate Auth Token regularly if compromised

### Step 3: Use Credentials in Make.com

When configuring Make.com automation:
1. Account SID → Twilio module connection
2. Auth Token → Twilio module connection
3. Phone Number → Used in Vapi configuration

---

## Call Flow

Understanding how calls route through your system:

```
1. Customer calls your Twilio number
   ↓
2. Twilio receives the call
   ↓
3. Webhook (https://api.vapi.ai/twilio) is triggered
   ↓
4. Call is routed to Vapi
   ↓
5. Vapi voice agent answers
   ↓
6. Call recorded and processed
   ↓
7. Make.com automation triggered
   ↓
8. Appointment saved to Airtable
```

---

## Testing

### Test 1: Incoming Call Verification

**Objective**: Verify Twilio can receive calls

1. Use a mobile phone (not the clinic phone)
2. Dial your new Twilio number
3. Listen for ring tone (not fast busy)
4. Expected result: Ring tone (agent not yet configured)
5. Hang up

**Expected Outcome**: ✓ Call is routed to Twilio

---

### Test 2: Webhook Configuration

**Objective**: Verify webhook URL is correctly set

1. In Twilio console, go to Phone Numbers → Active Numbers
2. Click your number
3. Scroll to "A Call Comes In"
4. Verify URL shows: `https://api.vapi.ai/twilio`
5. Verify Method is: POST

**Expected Outcome**: ✓ Webhook URL is configured correctly

---

### Test 3: Make a Test Call

**Note**: Complete this after Vapi is configured

1. Call your Twilio number from a mobile phone
2. Wait 5-10 seconds for connection
3. You should hear the Vapi voice agent greeting
4. Say: "Hello, can you hear me?"
5. Agent should respond naturally

**Expected Outcome**: ✓ Call routes to Vapi voice agent

---

## Monitoring

### View Call Logs

1. Go to "Monitoring" → "Logs" → "Voice"
2. See all incoming and outgoing calls
3. Click a call to view details:
   - Duration
   - Status
   - Timestamp
   - Caller ID
   - Error messages (if any)

### Check for Errors

Call status indicators:
- **Completed**: Successful call
- **No-answer**: Caller hung up or timeout
- **Failed**: Connection or configuration error
- **Busy**: Number was busy

### Monitor Costs

1. Go to "Account" → "Billing"
2. View real-time usage
3. See breakdown by service:
   - Inbound calls
   - Outbound calls
   - Phone number rental

**Estimate**: 
- Phone number: ~$1 USD/month
- Inbound calls: ~$0.0075 USD per minute
- Example: 200 calls @ 5 min avg = ~$7.50/month

---

## Troubleshooting

### Issue: Calls Not Reaching Twilio

**Symptoms**: 
- Call goes to voicemail
- "No route to destination" error
- Number appears disconnected

**Solutions**:
1. Verify phone number is active: Phone Numbers → Active Numbers
2. Check phone number status (should show "Active")
3. Verify you have credits/payment method active
4. Wait 15-30 minutes after purchase for number activation
5. Try calling from different phone

### Issue: Webhook Not Triggering

**Symptoms**:
- Calls received but not routed to Vapi
- Calls go to default Twilio voicemail
- No activity in Vapi logs

**Solutions**:
1. Verify webhook URL: `https://api.vapi.ai/twilio` (must be exact)
2. Verify HTTP Method is: POST
3. Verify Vapi is properly configured (see vapi-setup-guide.md)
4. Check Vapi has received the webhook:
   - Go to Vapi dashboard
   - View Twilio integration status
   - Should show "Connected"
5. Save phone number settings again
6. Wait 2-3 minutes for changes to propagate

### Issue: Call Fails Immediately

**Symptoms**:
- Call connects then immediately drops
- Error: "Call failed to connect to destination"
- Duration shows 0 seconds

**Solutions**:
1. Verify Vapi Twilio integration is active
2. Check Vapi account has active assistant
3. Verify Vapi API key in Make.com is correct
4. Check Vapi account has sufficient credits/quota
5. Review Twilio call logs for specific error codes
6. Contact Vapi support with call ID

### Issue: Audio Quality Issues

**Symptoms**:
- Caller can't hear agent
- Agent can't hear caller
- Echo or delay in conversation

**Solutions**:
1. Try calling from different location/network
2. Try different phone (mobile vs landline)
3. Check for network congestion
4. These typically resolve automatically
5. If persistent, contact Twilio support with call details

### Issue: High Call Costs

**Symptoms**:
- Unexpected charges
- Usage much higher than expected

**Solutions**:
1. Review call logs for spam/robocalls:
   - Monitor → Logs → Voice
   - Look for repeated numbers or short durations
2. Implement call screening in Vapi if needed
3. Set up alerts:
   - Account → Billing → Set spending limit
4. Review webhook configuration (may be triggering multiple times)
5. Check Make.com for duplicate automations

---

## Best Practices

1. **Enable Call Logging**: Always keep logs enabled for troubleshooting
2. **Monitor Usage**: Check billing weekly to catch anomalies
3. **Set Spending Limits**: Prevent unexpected charges
4. **Test After Changes**: Every configuration change should be tested
5. **Document Your Number**: Keep your phone number accessible in documentation
6. **Backup Credentials**: Store API keys securely (password manager recommended)
7. **Review Logs Regularly**: Check voice logs weekly for issues

---

## Next Steps

After Twilio is configured:

1. Save your Account SID and Auth Token
2. Confirm phone number is active
3. Verify webhook URL is set correctly
4. Proceed to `vapi-setup-guide.md` for voice agent configuration

---

**Last Updated**: June 2026
**Version**: 1.0
