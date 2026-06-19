# Twilio Phone Number Configuration
## Setup & Management Guide

---

## Table of Contents

1. [Phone Number Details](#phone-number-details)
2. [Configuration Settings](#configuration-settings)
3. [Webhook Configuration](#webhook-configuration)
4. [Capabilities](#capabilities)
5. [Usage & Management](#usage--management)
6. [Troubleshooting](#troubleshooting)

---

## Phone Number Details

### Number Information

**Phone Number**: +63[XXXXXXXXX]

**Country**: Philippines

**Region**: Naga City, Camarines Sur

**Type**: Virtual (Mobile or Geographic)

**Status**: Active

**Purchased Date**: [DATE]

**Renewal Date**: [DATE + 1 year]

### Number Setup Checklist

- [x] Phone number purchased
- [x] Number activated
- [x] Billing method on file
- [x] Webhook configured
- [x] Vapi connected
- [x] Testing completed

---

## Configuration Settings

### Basic Voice Configuration

| Setting | Value | Notes |
|---------|-------|-------|
| **Incoming Calls** | Enabled | Accepts inbound calls |
| **Outgoing Calls** | Enabled | Can make outbound calls |
| **SMS** | Disabled | Not needed for this project |
| **MMS** | Disabled | Not needed for this project |
| **Fax** | Disabled | Not needed for this project |

### Call Handling

| Setting | Configuration |
|---------|--------------|
| **Webhook URL** | https://api.vapi.ai/twilio |
| **HTTP Method** | POST |
| **Fallback URL** | (Leave blank) |
| **Timeout** | 60 seconds |
| **Caller ID** | [Your clinic number] |

### Advanced Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| **SIP Domain** | (Default) | SIP routing |
| **Geo Permission** | Enabled | Location-based features |
| **Emergency Address** | (Registered) | E911 compliance |

---

## Webhook Configuration

### Webhook URL

```
https://api.vapi.ai/twilio
```

**Do not modify this URL** - it's required for Vapi integration

### HTTP Method

```
POST
```

### How It Works

1. Caller dials your Twilio number
2. Twilio receives the call
3. Twilio sends a POST request to the webhook URL
4. Vapi receives the webhook and processes the call
5. Call is routed to your voice agent

### Webhook Payload

```json
{
  "CallSid": "CA[TWILIO_CALL_ID]",
  "AccountSid": "AC[YOUR_ACCOUNT_SID]",
  "From": "+63[CALLER_NUMBER]",
  "To": "+63[YOUR_CLINIC_NUMBER]",
  "CallStatus": "ringing",
  "Direction": "inbound",
  "Timestamp": "2026-06-20T10:30:00Z"
}
```

### Testing the Webhook

1. Make a test call to your number
2. Check Twilio Logs → Voice
3. Verify webhook shows "201 Created" or similar success status
4. Check Vapi logs to confirm call was received

---

## Capabilities

### Voice Calling

**Inbound Voice Calls**:
- ✓ Receive calls 24/7
- ✓ Route to Vapi webhook
- ✓ Handle multiple simultaneous calls
- ✓ International caller support

**Call Recording**:
- ✓ Can be enabled if needed
- ✓ Stored in Twilio account
- ✓ Can be retrieved for compliance/training

**Call Duration**:
- Maximum: 4 hours per call
- Recommended: 30 minutes typical appointment scheduling
- No limit on total minutes per month (pay-as-you-go)

### Call Features

| Feature | Status | Notes |
|---------|--------|-------|
| Call Transfer | Available | Not used in current setup |
| Conference Calls | Available | Not used in current setup |
| Call Recording | Disabled | Can be enabled |
| Caller ID Display | Enabled | Shows clinic number to caller |
| Voicemail | Disabled | Not needed |
| IVR Menu | N/A | Vapi handles all logic |

---

## Usage & Management

### Monthly Usage

**Estimated Usage** (assuming 200 incoming calls/month @ 5 min avg):

```
Phone Number Rental: $1.00 USD/month
Inbound Calls: 200 calls × 5 min = 1000 minutes @ ~$0.0075/min = $7.50/month
─────────────────────────────────────────────────────
Total Estimate: ~$8.50 USD/month
```

### Cost Breakdown

**Fixed Costs**:
- Phone number: $1.00/month
- Geographic or mobile number pricing varies slightly

**Variable Costs**:
- Inbound minutes: $0.0075 USD per minute (Philippines)
- Overage billing: Per-minute charges

### Managing Costs

1. **Monitor Usage**: Check Twilio billing dashboard weekly
2. **Set Alerts**: Enable spending alerts to prevent overages
3. **Review Logs**: Check for spam calls or unwanted traffic
4. **Optimize Duration**: Shorter calls = lower costs
5. **Off-Peak Hours**: Most calls are during business hours

### Account Management

**Account Settings Location**:
- Twilio Console → Account → Settings

**Key Settings**:
- Account name: [Your Clinic Name]
- Timezone: GMT+8 (Philippines)
- Default SMS Application: (Not configured)
- Default Voice Application: Vapi webhook

### Phone Number Management

**Active Numbers**:
- Twilio Console → Phone Numbers → Manage → Active Numbers
- Shows: Number, status, country, price, expiration

**Purchasing New Numbers**:
- Click "Buy a number"
- Select country/region
- Choose number
- Complete purchase

**Renewing Numbers**:
- Automatic renewal if billing active
- Set to renew before expiration date
- Can manually renew 30 days before expiration

---

## Integration Points

### Connected Systems

```
Your Twilio Number
    ↓
Twilio Infrastructure
    ↓
Webhook (https://api.vapi.ai/twilio)
    ↓
Vapi Voice Agent
    ↓
Make.com Automation
    ↓
Airtable Database
```

### Handoff Process

1. **Twilio** receives call
2. **Twilio** sends webhook to Vapi
3. **Vapi** processes conversation
4. **Vapi** calls Make.com tools
5. **Make.com** sends data to Airtable

---

## Monitoring & Analytics

### View Call Logs

**Location**: Twilio Console → Monitoring → Logs → Voice

**Information Available**:
- Date and time of call
- Caller phone number (From)
- Duration
- Status (completed, no-answer, failed)
- Cost
- Error codes (if applicable)

### Key Metrics

| Metric | Location | What It Means |
|--------|----------|--------------|
| Call Count | Logs | Number of calls received |
| Total Minutes | Logs | Sum of call durations |
| Success Rate | Logs | % of successful connections |
| Error Rate | Logs | % of failed calls |
| Cost | Billing | Actual charges incurred |

### Troubleshooting with Logs

**Call Shows "no-answer"**:
- Check if agent was available
- Verify Vapi is configured correctly

**Call Shows "failed"**:
- Check webhook URL
- Review error code in logs
- Verify internet connectivity

**Call Shows 0 seconds duration**:
- Likely webhook configuration issue
- Verify POST method is set correctly

---

## Security & Compliance

### Data Security

- Caller phone numbers are temporary
- Call recordings (if enabled) encrypted
- No patient data stored in Twilio
- All sensitive data handled by Make.com/Airtable

### Compliance

- **PII Handling**: Minimize PII in logs
- **Call Recording**: Get consent if recording
- **GDPR**: Comply with data retention policies
- **Local Laws**: Follow Philippines telecommunications regulations

### Best Practices

1. Never share Account SID or Auth Token
2. Rotate credentials periodically
3. Monitor for unauthorized activity
4. Disable unused features
5. Keep records for audit purposes

---

## Maintenance

### Regular Tasks

**Daily**:
- Monitor for unusual call volume
- Check for error spikes

**Weekly**:
- Review call logs for issues
- Check billing dashboard
- Verify webhook is functioning

**Monthly**:
- Review usage patterns
- Update documentation
- Test call flow end-to-end

### Annual Tasks

- Renew phone number
- Review pricing and consider alternatives
- Audit security settings
- Plan for growth/scaling

---

## Troubleshooting

### Issue: Calls Not Coming Through

**Check**:
1. Phone number is active in Twilio console
2. Webhook URL is correct: `https://api.vapi.ai/twilio`
3. HTTP method is POST
4. Vapi is configured and connected
5. No firewall blocking the webhook

**Solution**:
1. Verify all settings match exactly
2. Test with a manual call
3. Check logs for errors
4. Contact Twilio support if issue persists

### Issue: Webhook Returning Errors

**Check**:
1. Vapi account is active and has credits
2. Assistant is enabled
3. Twilio integration in Vapi is configured
4. API credentials are correct

**Solution**:
1. Review Vapi logs for errors
2. Verify Twilio connection in Vapi settings
3. Test Vapi independently
4. Regenerate API credentials if needed

### Issue: High Costs

**Check**:
1. Call volume is as expected
2. Calls aren't prolonged due to errors
3. No spam or accidental calls
4. per-minute rates are standard

**Solution**:
1. Review call logs for unusual patterns
2. Implement call screening if needed
3. Optimize conversation flow to reduce duration
4. Set spending alerts

### Issue: Poor Audio Quality

**Check**:
1. Caller's internet connection
2. Network congestion
3. Twilio service status

**Solution**:
1. Have caller try again later
2. Have caller check connection
3. Is usually temporary and resolves automatically

---

## Emergency Procedures

### If Service Goes Down

1. Check Twilio status page: https://status.twilio.com
2. Verify webhook endpoint is responding
3. Check Vapi status
4. Contact Twilio support if not resolving

### If Phone Number Gets Compromised

1. Disable the number immediately
2. Purchase a new number
3. Update all documentation
4. Reconfigure webhooks
5. Contact Twilio security

### Disaster Recovery

- Always have backup phone number option
- Keep Twilio account backup credentials
- Document all configurations
- Have alternate contact method for patients

---

## Reference Information

### Twilio Account Credentials

```
Account SID: AC[XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX]
Auth Token: [XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX]
Phone Number: +63[XXXXXXXXX]
```

(Keep this secure - never share)

### Important URLs

- Twilio Console: https://console.twilio.com
- Phone Numbers: https://console.twilio.com/phone-numbers
- Call Logs: https://console.twilio.com/monitor/logs/calls
- Billing: https://console.twilio.com/account/billing

---

**Last Updated**: June 2026
**Version**: 1.0
