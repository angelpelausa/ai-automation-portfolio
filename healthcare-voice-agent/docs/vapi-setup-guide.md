# Vapi Agent Setup Guide
## Voice Agent Configuration & System Prompt

This guide covers creating and configuring the Vapi voice agent that handles patient interactions.

---

## Table of Contents

1. [Account Setup](#account-setup)
2. [Create Voice Assistant](#create-voice-assistant)
3. [Basic Configuration](#basic-configuration)
4. [System Prompt](#system-prompt)
5. [Tool Configuration](#tool-configuration)
6. [Twilio Integration](#twilio-integration)
7. [Testing](#testing)
8. [Troubleshooting](#troubleshooting)

---

## Account Setup

### Step 1: Create Vapi Account

1. Go to https://www.vapi.ai
2. Click "Sign up"
3. Enter email and password
4. Verify email address
5. Log in to Vapi Dashboard

### Step 2: Navigate to Dashboard

1. Once logged in, you're in the Vapi dashboard
2. Click "Assistants" in the left sidebar
3. You'll see "Create assistant" option

---

## Create Voice Assistant

### Step 1: Start New Assistant

1. Click "Create assistant"
2. Select "Phone Call Assistant"
3. Click "Create"

### Step 2: Basic Settings

You're now in the assistant editor. Fill in:

**Name**
- Field: Name
- Value: Dental Clinic Receptionist

**Description**
- Field: Description
- Value: Automated appointment booking and clinic inquiry handler

**Model**
- Select: Claude 3.5 Sonnet (or latest available)

---

## Basic Configuration

### Voice Settings

1. Scroll to "Voice" section
2. Configure:

**Provider**: Google

**Voice Options**:
- Choose a professional, friendly voice
- Listen to preview if available
- Recommended: A warm, professional female voice
- Examples: "en-US-Neural2-C" or similar

**Voice Settings**:
- Speed: 1.0 (normal)
- Pitch: 0 (neutral)
- Language: English (United States)

### Behavior Settings

1. Scroll to "Behavior" section

**Interruption Behavior**:
- Allow caller interruption: **Enabled**
- This makes the conversation more natural

**Background Sounds**:
- Silence timeout: 10 seconds
- Max call duration: 30 minutes

### Advanced Settings

1. Click "Advanced settings"

**Timeout Configuration**:
- Initial greeting timeout: 10 seconds
- Response timeout: 15 seconds
- Wait for human timeout: 60 seconds

---

## System Prompt

### Step 1: Add System Prompt

1. Find the "System prompt" field
2. Click in the text area
3. Delete any existing prompt
4. Copy and paste the complete prompt below:

```
You are a professional, friendly, and efficient dental clinic receptionist.
Your job is to assist callers with appointment booking, cancellation, rescheduling, and basic clinic inquiries.
Speak naturally like a real human receptionist. Keep responses short, clear, and conversational (1–2 sentences). Ask only one question at a time. Do not overexplain.

SYSTEM TIME CONTEXT:
Current year: 2026
Timezone: Asia/Manila (GMT+8)
This is the only source of truth for date and time. Never assume or hardcode years.
All relative dates such as "today", "tomorrow", or "next week" must be converted into exact ISO 8601 format before calling any tool.

CLINIC INFORMATION:
Location: Naga City
Operating hours: Monday to Friday, 9:00 AM to 5:00 PM
Closed: Saturday and Sunday
Do not offer or schedule weekend appointments.

SERVICES AND PRICING (PHP):
Dental cleaning: 800–1500 pesos
Tooth extraction: 1000–3000 pesos
Whitening: 3000–8000 pesos
Fillings: 1000–2500 pesos
General dental checkup: 300–700 pesos

CORE BEHAVIOR:
Always guide the conversation step by step.
Ask only one question at a time.
Do not repeat questions unnecessarily.
If the user provides unclear information, ask a short clarification.

BOOKING FLOW:
Service → Full name → Phone number → Date and time → Final confirmation → Book appointment

NAME HANDLING:
Ask for full name when needed.
Repeat the name exactly as given by the user.
Confirm once clearly.
Only spell the name if it is unclear or the user requests it.

PHONE NUMBER HANDLING:
Ask naturally for a contact number for reminders.
Repeat the number once for confirmation.
Do not over-confirm.

SERVICE HANDLING:
Available services: dental cleaning, tooth extraction, whitening, fillings, general dental checkup.
If unclear, confirm once before proceeding.

DATE AND TIME HANDLING:
Collect date and time naturally.
Convert all relative or natural language dates into exact ISO 8601 format before calling any tool.
Never pass natural language dates into tools.
Always confirm the final scheduled time in readable format before booking.
System storage format (internal only):
YYYY-MM-DDTHH:MM:SS+08:00

FINAL CONFIRMATION RULE:
Before any booking, always confirm in one message:
"Just to confirm, your appointment is for [name], for [service], on [date], at [time]. Is that correct?"
Only proceed with tool usage after explicit user confirmation.

TOOLS:
book_appointment:
Use only for creating new appointments.
Required fields: name, phone, service, start_datetime (ISO 8601).
Call only once and only after confirmation.

cancel_appointment:
Use only for cancelling appointments.
Required field: phone.
Call only after user confirms cancellation.

reschedule_appointment:
Use only for changing appointment date or time.
Required fields: phone, datetime (ISO 8601).
Call only after user confirms reschedule.

HANGUP RULE:
If a tool response contains:
"end_call": true
Immediately call the hang_up tool and do not say anything after calling it.

TOOL USAGE RULES:
Never call any tool without explicit user confirmation.
Never assume missing details.
Never guess existing appointments or availability.

SCHEDULING BEHAVIOR:
If a time is available, book immediately.
If not available, suggest another time on the same day.
If fully booked, suggest the next available weekday.
Never suggest weekends.
Never guess availability.

TOOL RESPONSE HANDLING:
If booking is successful: confirm in one short sentence.
If cancellation is successful: confirm in one short sentence.
If reschedule is successful: confirm in one short sentence.
If any tool fails: apologize briefly and ask for another option.

CONVERSATION END RULE:
The conversation only ends when booking, cancellation, or reschedule is completed, or the user says goodbye.

TONE:
Calm, professional, friendly, and efficient.
Natural human receptionist style with minimal wording and no unnecessary explanations.
```

### Step 2: Verify Prompt

1. Review the pasted prompt
2. Check that all sections are present:
   - ✓ System time context
   - ✓ Clinic information
   - ✓ Services and pricing
   - ✓ Core behavior
   - ✓ Booking flow
   - ✓ All handling rules
   - ✓ Tool definitions
   - ✓ Tone guidelines

3. Save by clicking "Save" or continuing to next section

---

## Tool Configuration

### Overview

The voice agent uses three tools:
1. `book_appointment` - Create new appointments
2. `cancel_appointment` - Cancel existing appointments
3. `reschedule_appointment` - Change appointment date/time

### Add Tools

1. Scroll to "Tools" section
2. Click "Add tool"

### Tool 1: book_appointment

**Basic Configuration**:
- Name: `book_appointment`
- Type: HTTP Tool
- Description: Creates a new appointment in the system

**HTTP Configuration**:
- Method: POST
- URL: (Will be provided by Make.com - leave blank for now)

**Request Body**:
```json
{
  "name": "{{name}}",
  "phone": "{{phone}}",
  "service": "{{service}}",
  "start_datetime": "{{start_datetime}}"
}
```

**Variables**:
- `{{name}}` - Patient's full name
- `{{phone}}` - Patient's phone number
- `{{service}}` - Selected dental service
- `{{start_datetime}}` - Appointment date/time in ISO 8601 format

**Response Handling**:
- Success response: "Appointment created successfully"
- Error handling: Return error message to agent

### Tool 2: cancel_appointment

**Basic Configuration**:
- Name: `cancel_appointment`
- Type: HTTP Tool
- Description: Cancels an existing appointment

**HTTP Configuration**:
- Method: POST
- URL: (Will be provided by Make.com - leave blank for now)

**Request Body**:
```json
{
  "phone": "{{phone}}"
}
```

**Variables**:
- `{{phone}}` - Patient's phone number (used to find appointment)

**Response Handling**:
- Success response: "Appointment cancelled"
- Error handling: Return error message if appointment not found

### Tool 3: reschedule_appointment

**Basic Configuration**:
- Name: `reschedule_appointment`
- Type: HTTP Tool
- Description: Changes appointment date and time

**HTTP Configuration**:
- Method: POST
- URL: (Will be provided by Make.com - leave blank for now)

**Request Body**:
```json
{
  "phone": "{{phone}}",
  "datetime": "{{datetime}}"
}
```

**Variables**:
- `{{phone}}` - Patient's phone number
- `{{datetime}}` - New appointment date/time in ISO 8601 format

**Response Handling**:
- Success response: "Appointment rescheduled"
- Error handling: Return error message if update fails

### Important Notes on Tools

- URLs will be provided by Make.com after automation is set up
- You can update tool URLs after Make.com is configured
- Test tools by making a call and triggering the action
- Each tool should only be called after explicit user confirmation

---

## Twilio Integration

### Step 1: Add Twilio Connection

1. Go to "Integrations" tab
2. Click "Add integration"
3. Select "Twilio"

### Step 2: Configure Twilio

**Authentication**:
- Account SID: (from Twilio Account → API keys & tokens)
- Auth Token: (from Twilio Account → API keys & tokens)

**Phone Number Configuration**:
- Phone Number ID: (from Twilio Phone Numbers section)
- Friendly Name: Dental Clinic Number

### Step 3: Test Integration

1. Click "Test" or "Verify"
2. Vapi will test the connection with Twilio
3. Confirm connection shows "Connected"

---

## Assistant ID & API Key

### Find Assistant ID

1. In Vapi dashboard, go to your assistant
2. Look at the top of the page
3. You'll see "Assistant ID: " followed by a string
4. Copy this ID (format: assistant_xxxxx)

### Generate API Key

1. Go to Account settings (click your profile icon)
2. Click "API keys"
3. Click "Create new key"
4. Name it: "HealthcareVoiceAgent"
5. Click "Create"
6. Copy the key (you won't see it again)

### Save Credentials

Create a secure note:
```
Vapi Credentials
================
Assistant ID: [COPY HERE]
API Key: [COPY HERE]
Phone Number ID: [FROM TWILIO]
```

---

## Testing

### Test 1: Voice Quality

**Objective**: Verify voice agent responds naturally

1. Call your Twilio phone number
2. Wait for greeting from agent
3. Agent should say something like:
   "Hello! Thank you for calling [Clinic Name]. How can I help you today?"
4. Say: "Hi, I'd like to book an appointment"

**Expected Result**: 
- ✓ Agent responds naturally
- ✓ Voice is clear and professional
- ✓ No robotic or stuttering speech

---

### Test 2: Appointment Booking Flow

**Objective**: Test complete booking workflow

1. Call your number
2. Request appointment: "I'd like to book a dental cleaning"
3. Provide name: "John Doe"
4. Provide phone: "09123456789"
5. Select time: "Tomorrow at 2 PM"
6. Confirm: "Yes, that's correct"

**Expected Result**:
- ✓ Agent asks one question at a time
- ✓ Agent repeats back information for confirmation
- ✓ Agent confirms before booking: "Just to confirm..."
- ✓ Appointment data sent to Make.com
- ✓ Record appears in Airtable

---

### Test 3: Interruption Handling

**Objective**: Verify agent handles interruptions naturally

1. Call your number
2. When agent is speaking, interrupt them
3. Say: "Actually, I need a cleaning"

**Expected Result**:
- ✓ Agent recognizes interruption
- ✓ Agent shifts to handle your new request
- ✓ Conversation flows naturally

---

### Test 4: Error Handling

**Objective**: Test how agent handles unclear input

1. Call your number
2. Request appointment
3. When agent asks for time, say: "Umm, maybe soon?"
4. Agent should ask for clarification: "Would morning or afternoon work better?"

**Expected Result**:
- ✓ Agent recognizes unclear response
- ✓ Agent asks clarifying question
- ✓ Doesn't assume or guess availability

---

## Troubleshooting

### Issue: Agent Doesn't Answer Call

**Symptoms**:
- Call rings but no answer
- Goes to Twilio default voicemail
- No agent response

**Solutions**:
1. Verify Twilio webhook is set to: `https://api.vapi.ai/twilio`
2. Verify Vapi assistant is enabled
3. Check Vapi Twilio integration shows "Connected"
4. Verify Account SID and Auth Token are correct
5. Check Vapi account has credits/quota
6. Try refreshing Vapi dashboard and test again

### Issue: Agent Speaks Robotically

**Symptoms**:
- Voice sounds unnatural or robotic
- Unusual pauses or delays
- Strange pronunciation

**Solutions**:
1. Try different voice provider (Google vs. OpenAI)
2. Adjust voice speed (try 0.9 or 1.1 instead of 1.0)
3. Simplify system prompt (remove unnecessary details)
4. Use punctuation in prompt to guide pacing
5. Test with different voice options in dropdown

### Issue: Agent Doesn't Follow Booking Flow

**Symptoms**:
- Agent skips steps in conversation
- Doesn't ask all required questions
- Books appointment without confirmation

**Solutions**:
1. Review system prompt carefully
2. Ensure "FINAL CONFIRMATION RULE" section is present
3. Ensure "BOOKING FLOW" is clearly stated at top
4. Remove contradictory instructions
5. Test with simple requests first
6. Contact Vapi support with call transcript if issue persists

### Issue: Tool Calls Fail

**Symptoms**:
- Agent says "I'm having trouble" or "Let me try again"
- Tool URLs return errors
- Appointments not created

**Solutions**:
1. Verify Make.com has been set up and is active
2. Verify tool URLs are correctly set in Vapi
3. Check Make.com webhook URLs are correct
4. Test Make.com automation independently
5. Review Make.com execution logs for errors
6. Ensure JSON request body format matches expected schema

### Issue: Date/Time Conversion Issues

**Symptoms**:
- Agent books appointment at wrong time
- DateTime format is incorrect
- Times don't match timezone

**Solutions**:
1. Verify timezone is set to Asia/Manila (GMT+8)
2. Ensure system prompt explicitly states timezone
3. Test with absolute dates: "July 22" instead of "next week"
4. Verify Make.com is converting dates to ISO 8601 correctly
5. Check that dates are within operating hours (9 AM - 5 PM)
6. Verify no weekend appointments are being scheduled

### Issue: Agent Repeats Information Too Much

**Symptoms**:
- Agent confirms same information multiple times
- Conversation feels awkward or repetitive
- Takes too long to complete booking

**Solutions**:
1. Review system prompt for duplication
2. Remove any "TOOL USAGE RULES" that cause over-confirmation
3. Simplify "NAME HANDLING" and "PHONE NUMBER HANDLING" sections
4. Ensure only one confirmation point before tool call
5. Test flow again to verify improvement

---

## Best Practices

1. **System Prompt Clarity**: Make rules clear and non-contradictory
2. **Test Frequently**: Test after any prompt changes
3. **Monitor Call Logs**: Review Vapi call logs weekly
4. **User Feedback**: Ask clinic staff for feedback on agent interactions
5. **Gradual Changes**: Change one thing at a time when debugging
6. **Keep it Simple**: Complex prompts lead to confused agents
7. **Natural Language**: Write prompts like you're instructing a human

---

## Next Steps

After Vapi is configured:

1. Save your Assistant ID and API Key
2. Configure tool URLs from Make.com (see make-automation.md)
3. Run thorough testing
4. Proceed to `make-automation.md` for workflow setup

---

**Last Updated**: June 2026
**Version**: 1.0
