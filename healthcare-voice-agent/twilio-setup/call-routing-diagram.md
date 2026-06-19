# Call Routing Diagram
## Healthcare Voice Agent System Flow

---

## Table of Contents

1. [High-Level Architecture](#high-level-architecture)
2. [Complete Call Flow](#complete-call-flow)
3. [Component Interactions](#component-interactions)
4. [Appointment Booking Flow](#appointment-booking-flow)
5. [Appointment Cancellation Flow](#appointment-cancellation-flow)
6. [Appointment Rescheduling Flow](#appointment-rescheduling-flow)
7. [Data Flow](#data-flow)
8. [Error Handling](#error-handling)

---

## High-Level Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     EXTERNAL WORLD                          │
│  ┌──────────┐  Incoming Call  ┌──────────────────────────┐ │
│  │  Caller  │───────────────→ │  Twilio Phone Number     │ │
│  └──────────┘                 │  +63[XXXXXXXXX]          │ │
│                               └────────────┬──────────────┘ │
└───────────────────────────────────────────┼─────────────────┘
                                            │
                                    Webhook POST
                                            │
┌───────────────────────────────────────────▼─────────────────┐
│                    VAPI VOICE AGENT                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  • Receives call                                       │ │
│  │  • Processes natural language                         │ │
│  │  • Guides appointment booking flow                    │ │
│  │  • Calls tools (book/cancel/reschedule)             │ │
│  │  • Synthesizes voice responses                        │ │
│  └────────────────────────────────────────────────────────┘ │
└───────────────────────┬──────────────────────────────────────┘
                        │
                HTTP POST (tool call)
                        │
┌───────────────────────▼──────────────────────────────────────┐
│                   MAKE.COM AUTOMATION                        │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  • Receives tool call from Vapi                       │ │
│  │  • Processes appointment booking/cancellation         │ │
│  │  • Validates appointment details                      │ │
│  │  • Sends data to Airtable                             │ │
│  └────────────────────────────────────────────────────────┘ │
└───────────────────────┬──────────────────────────────────────┘
                        │
                API Request
                        │
┌───────────────────────▼──────────────────────────────────────┐
│                   AIRTABLE DATABASE                          │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  • Stores appointment records                          │ │
│  │  • Maintains patient information                       │ │
│  │  • Provides single source of truth                    │ │
│  └────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

---

## Complete Call Flow

### Step-by-Step Journey

```
1. CUSTOMER INITIATES CALL
   ├─ Dials your Twilio phone number: +63[XXXXXXXXX]
   ├─ Call signal transmitted to Twilio infrastructure
   └─ Status: "Ringing"

2. TWILIO RECEIVES CALL
   ├─ Twilio API accepts incoming call
   ├─ Extracts caller phone number (From: +63YYYYYYYYYY)
   ├─ Extracts clinic phone number (To: +63XXXXXXXXX)
   ├─ Generates unique Call SID
   └─ Status: "Incoming"

3. TWILIO SENDS WEBHOOK
   ├─ Sends POST request to: https://api.vapi.ai/twilio
   ├─ Payload includes:
   │  ├─ CallSid: CA[TWILIO_ID]
   │  ├─ From: +63YYYYYYYYYY
   │  ├─ To: +63XXXXXXXXX
   │  └─ CallStatus: "ringing"
   └─ Status: "Webhook Sent"

4. VAPI RECEIVES WEBHOOK
   ├─ Vapi API receives webhook from Twilio
   ├─ Creates phone call session
   ├─ Loads assistant configuration
   ├─ Verifies call routing
   └─ Status: "Call Session Created"

5. VAPI INITIATES VOICE AGENT
   ├─ Agent activates for this call
   ├─ Loads system prompt
   ├─ Loads tools (book/cancel/reschedule)
   ├─ Prepares voice synthesis
   └─ Status: "Agent Ready"

6. VOICE AGENT GREETS CALLER
   ├─ Synthesizes greeting: "Hello! Thank you for calling..."
   ├─ Sends audio to Twilio
   ├─ Twilio transmits to caller's phone
   ├─ Starts speech recognition
   └─ Status: "Listening"

7. CALLER PROVIDES INPUT
   ├─ Caller speaks natural language
   ├─ Twilio captures audio
   ├─ Vapi performs speech-to-text
   ├─ Vapi processes with LLM
   └─ Status: "Processing Response"

8. AGENT RESPONDS & GUIDES
   ├─ Agent analyzes caller intent
   ├─ Determines next question
   ├─ Continues conversation flow
   └─ Loop back to step 7 or proceed to step 9

9. CALLER CONFIRMS BOOKING
   ├─ Caller confirms appointment details
   ├─ Agent validates confirmation
   └─ Status: "Ready to Book"

10. VAPI CALLS TOOL: book_appointment
    ├─ Tool: HTTP POST to Make.com
    ├─ Data:
    │  ├─ name: "John Doe"
    │  ├─ phone: "+63YYYYYYYYYY"
    │  ├─ service: "Dental cleaning"
    │  └─ start_datetime: "2026-07-22T14:30:00+08:00"
    └─ Status: "Tool Call Sent"

11. MAKE.COM RECEIVES REQUEST
    ├─ Make scenario triggered
    ├─ Module 1 (Twilio) already captured call
    ├─ Module 2 processes appointment data
    └─ Status: "Processing Appointment"

12. MAKE.COM CREATES AIRTABLE RECORD
    ├─ Connects to Airtable API
    ├─ Creates new Appointments record:
    │  ├─ Name: "John Doe"
    │  ├─ Phone: "+63YYYYYYYYYY"
    │  ├─ Service: "Dental cleaning"
    │  ├─ Date: "2026-07-22"
    │  ├─ Time: "14:30"
    │  ├─ DateTime: "2026-07-22T14:30:00+08:00"
    │  ├─ Status: "Booked"
    │  └─ CreatedAt: [timestamp]
    └─ Status: "Record Created"

13. AIRTABLE CONFIRMS
    ├─ Record successfully stored
    ├─ Returns confirmation to Make
    └─ Status: "Confirmed in Database"

14. VAPI RECEIVES CONFIRMATION
    ├─ Tool response: "success"
    ├─ Agent acknowledges booking
    ├─ Provides final confirmation to caller
    └─ Status: "Call Complete"

15. CALLER & AGENT DISCONNECT
    ├─ Caller hangs up
    ├─ Twilio closes call session
    ├─ Vapi releases resources
    └─ Status: "Call Ended"

16. APPOINTMENT RECORDED
    ├─ Appointment visible in Airtable
    ├─ Available for clinic staff review
    ├─ Reminder system can be triggered
    └─ Status: "Complete"
```

---

## Component Interactions

### Synchronous Calls (Real-time)

```
Vapi → Make.com (HTTP POST for book_appointment)
├─ Request sent immediately when tool is called
├─ Waits for response from Make
├─ Timeout: ~30 seconds
└─ Agent responds based on result

Twilio → Vapi (Webhook for incoming call)
├─ Sent immediately when call arrives
├─ Vapi processes synchronously
├─ Timeout: ~5 seconds
└─ Call connects or fails

Make → Airtable (API call to create record)
├─ Sent immediately when appointment confirmed
├─ Airtable stores record
├─ Timeout: ~10 seconds
└─ Confirmation returned to Make
```

### Asynchronous Processes (Background)

```
Vapi → Speech Synthesis
├─ Text converted to audio in background
├─ Streamed to Twilio
├─ No blocking

Caller → Twilio (Audio transmission)
├─ Continuous audio stream
├─ Real-time bidirectional
└─ Network dependent
```

---

## Appointment Booking Flow

### Complete Booking Sequence

```
START: Caller dials clinic number
│
├─ Agent: "Hello! How can I help you today?"
│
└─ Caller: "I want to book an appointment"
  │
  ├─ Agent identifies: INTENT = BOOKING
  │
  └─ Agent: "Great! What service are you interested in?"
    │
    └─ Caller: "Dental cleaning"
      │
      ├─ Agent verifies: SERVICE = "Dental cleaning" ✓
      │
      └─ Agent: "Perfect! Can I have your full name?"
        │
        └─ Caller: "Maria Santos"
          │
          ├─ Agent validates: NAME = "Maria Santos" ✓
          │
          └─ Agent: "Thank you, Maria. What's your phone number?"
            │
            └─ Caller: "09123456789"
              │
              ├─ Agent validates: PHONE = "09123456789" ✓
              │
              └─ Agent: "When would you like to come in?"
                │
                ├─ Agent suggests available times
                │
                └─ Caller: "Tuesday at 2 PM"
                  │
                  ├─ Agent converts: DATE=2026-07-23, TIME=14:00
                  ├─ Agent validates: Tuesday ✓, 14:00 in hours ✓
                  │
                  └─ Agent: "Just to confirm: Maria Santos, 
                             dental cleaning, Tuesday July 23 at 2:00 PM.
                             Correct?"
                    │
                    └─ Caller: "Yes!"
                      │
                      ├─ Agent creates tool call:
                      │  book_appointment {
                      │    name: "Maria Santos",
                      │    phone: "+639123456789",
                      │    service: "Dental cleaning",
                      │    start_datetime: "2026-07-23T14:00:00+08:00"
                      │  }
                      │
                      └─ Make.com receives request
                        │
                        ├─ Creates Airtable record
                        ├─ Airtable confirms: SUCCESS ✓
                        │
                        └─ Agent confirms: "Your appointment is booked!
                                           See you Tuesday!"
                          │
                          └─ Caller hangs up
                            │
                            └─ END: Appointment recorded in system
```

---

## Appointment Cancellation Flow

### Cancellation Sequence

```
START: Caller dials clinic number
│
├─ Agent: "Hello! How can I help you?"
│
└─ Caller: "I need to cancel my appointment"
  │
  ├─ Agent identifies: INTENT = CANCELLATION
  │
  └─ Agent: "I can help with that. What's the phone number on your appointment?"
    │
    └─ Caller: "09987654321"
      │
      ├─ Agent validates: PHONE = "09987654321" ✓
      │
      └─ Make would look up: Phone exists in Airtable
        │
        ├─ Appointment found: Dental filling, Thursday 2 PM
        │
        └─ Agent: "I found your appointment for dental filling
                   on Thursday at 2:00 PM. Correct?"
          │
          └─ Caller: "Yes, cancel it please"
            │
            ├─ Agent confirms: CANCELLATION REQUESTED ✓
            │
            └─ Agent creates tool call:
               cancel_appointment {
                 phone: "+639987654321"
               }
              │
              └─ Make.com receives request
                │
                ├─ Updates Airtable record
                ├─ Sets Status: "Cancelled"
                ├─ Airtable confirms: SUCCESS ✓
                │
                └─ Agent confirms: "Your appointment has been cancelled.
                                    Feel free to call back to reschedule!"
                  │
                  └─ END: Appointment marked as cancelled
```

---

## Appointment Rescheduling Flow

### Rescheduling Sequence

```
START: Caller dials clinic number
│
├─ Agent: "Hello! How can I help you?"
│
└─ Caller: "I need to reschedule my appointment"
  │
  ├─ Agent identifies: INTENT = RESCHEDULE
  │
  └─ Agent: "No problem. What's the phone number on your appointment?"
    │
    └─ Caller: "09555123456"
      │
      ├─ Agent validates: PHONE = "09555123456" ✓
      │
      └─ Make would look up: Phone in Airtable
        │
        ├─ Appointment found: Checkup, Friday 10 AM
        │
        └─ Agent: "I found your checkup on Friday at 10:00 AM.
                   When would you prefer instead?"
          │
          └─ Caller: "Next week, Tuesday at 3 PM"
            │
            ├─ Agent converts: DATE=2026-07-29, TIME=15:00
            ├─ Agent validates: Tuesday ✓, 15:00 in hours ✓
            │
            └─ Agent: "Just to confirm: your appointment moved to
                       Tuesday, July 29 at 3:00 PM. Correct?"
              │
              └─ Caller: "Perfect!"
                │
                ├─ Agent creates tool call:
                │  reschedule_appointment {
                │    phone: "+639555123456",
                │    datetime: "2026-07-29T15:00:00+08:00"
                │  }
                │
                └─ Make.com receives request
                  │
                  ├─ Updates Airtable record
                  ├─ New DateTime: 2026-07-29T15:00:00+08:00
                  ├─ Status remains: "Booked"
                  ├─ Airtable confirms: SUCCESS ✓
                  │
                  └─ Agent confirms: "Your appointment is rescheduled
                                      for Tuesday at 3 PM. See you then!"
                    │
                    └─ END: Appointment updated in system
```

---

## Data Flow

### From Call to Database

```
CALL INITIATION
    │
    ├─ Caller speaks
    │
SPEECH-TO-TEXT CONVERSION
    │
    ├─ Audio → Text
    │ "I want a dental cleaning on Tuesday"
    │
NATURAL LANGUAGE PROCESSING
    │
    ├─ Extract entities:
    │  ├─ Service: "dental cleaning"
    │  ├─ Date: "Tuesday" → "2026-07-23"
    │  └─ Time: (to be provided)
    │
AGENT PROCESSING
    │
    ├─ Match against system prompt rules
    ├─ Validate against business logic
    └─ Generate appropriate response
    │
TEXT-TO-SPEECH CONVERSION
    │
    ├─ Response text → Audio
    │ "Perfect! What time works for you?"
    │
TOOL CALL PREPARATION
    │
    ├─ Collect all required fields:
    │  ├─ name: "Maria Santos"
    │  ├─ phone: "+639123456789"
    │  ├─ service: "Dental cleaning"
    │  └─ start_datetime: "2026-07-23T14:30:00+08:00"
    │
HTTP REQUEST (Vapi → Make)
    │
    ├─ POST to webhook URL
    ├─ JSON payload with appointment data
    │
MAKE.COM PROCESSING
    │
    ├─ Module 1: Receives call info from Twilio
    ├─ Module 2: Routes to Vapi (already completed)
    ├─ Module 3: Sleep 30 seconds
    ├─ Module 4: Call Airtable API
    │
AIRTABLE RECORD CREATION
    │
    ├─ Converts payload to fields:
    │  ├─ Name: "Maria Santos"
    │  ├─ Phone: "+639123456789"
    │  ├─ Service: "Dental cleaning"
    │  ├─ Date: "2026-07-23"
    │  ├─ Time: "14:30"
    │  ├─ DateTime: "2026-07-23T14:30:00+08:00"
    │  ├─ Status: "Booked"
    │  └─ CreatedAt: [auto-timestamp]
    │
DATABASE STORAGE
    │
    ├─ Record stored in Appointments table
    ├─ Assigned unique record ID
    ├─ Indexed and available for queries
    │
CONFIRMATION RETURN
    │
    ├─ Airtable → Make.com: "201 Created"
    ├─ Make.com → Vapi: "success"
    ├─ Vapi → Caller: "Your appointment is booked!"
    │
END
    │
    └─ Appointment now in system for clinic staff
```

---

## Error Handling

### Error Scenarios & Recovery

```
1. WEBHOOK TIMEOUT (Twilio → Vapi doesn't respond)
   │
   ├─ Twilio waits 5 seconds
   ├─ Twilio: "No response from webhook"
   ├─ Call fails to connect
   │
   └─ RECOVERY:
      ├─ Check Vapi service status
      ├─ Verify webhook URL in Twilio
      ├─ Verify Twilio integration in Vapi
      └─ Retry call

2. TOOL CALL FAILS (Vapi → Make returns error)
   │
   ├─ Tool response: "error"
   ├─ Error message: "Invalid datetime"
   │
   └─ AGENT RECOVERY:
      ├─ Agent: "Let me try that again"
      ├─ Agent asks caller to repeat information
      └─ Retry tool call with corrected data

3. AIRTABLE WRITE FAILS (Make → Airtable error)
   │
   ├─ Airtable returns: "401 Unauthorized"
   ├─ Possible cause: Invalid token, expired token
   │
   └─ RECOVERY:
      ├─ Make retries with exponential backoff
      ├─ If persistent: Check API token
      ├─ Regenerate token if needed
      └─ Test connection

4. CALLER PROVIDES INVALID DATA
   │
   ├─ Caller: "Umm, maybe next month sometime"
   ├─ Vague input detected
   │
   └─ AGENT RECOVERY:
      ├─ Agent: "Would morning or afternoon work?"
      ├─ Agent clarifies ambiguous input
      ├─ Loop until clear information provided
      └─ Then proceed with booking

5. NO AVAILABILITY AT REQUESTED TIME
   │
   ├─ Caller requests: "Friday 5 PM"
   ├─ Check: Friday is available, but 5 PM is after hours
   │
   └─ AGENT RECOVERY:
      ├─ Agent: "We close at 5 PM. How about 4:30 PM instead?"
      ├─ Agent suggests alternative time
      └─ Caller confirms and books alternative

6. NETWORK INTERRUPTION
   │
   ├─ Caller's or clinic's internet drops
   ├─ Audio cuts out mid-conversation
   │
   └─ RECOVERY:
      ├─ Twilio ends call after timeout
      ├─ Caller dials again
      ├─ Agent restarts fresh conversation
      └─ Booking completes on retry
```

---

## Timing Diagram

### Call Timeline

```
Time    Component          Action              Status
────────────────────────────────────────────────────────────
0s      Caller            Dials number        INITIATING
0.5s    Twilio            Receives call       ROUTING
1s      Twilio            Sends webhook       CONNECTING
1.5s    Vapi              Receives webhook    LOADING_AGENT
2s      Vapi              Initializes agent   READY
2.5s    Vapi              Synthesizes audio   GREETING
3s      Twilio            Transmits audio     RINGING
3.5s    Caller            Hears greeting      LISTENING
5s      Caller            Speaks request      SPEAKING
6s      Vapi              Processes speech    UNDERSTANDING
6.5s    LLM               Generates response  PROCESSING
7s      Vapi              Synthesizes audio   GENERATING
7.5s    Twilio            Sends audio         TRANSMITTING
8s      Caller            Hears response      RESPONDING
...     [conversation loop continues]
...
90s     Caller            Confirms booking    CONFIRMED
91s     Vapi              Calls tool          TOOL_CALL
92s     Make              Receives request    PROCESSING
93s     Airtable          Creates record      CREATING
94s     Airtable          Confirms creation   SUCCESS
95s     Make              Returns result      CONFIRMED
96s     Vapi              Receives result     ACKNOWLEDGED
97s     Vapi              Synthesizes audio   CLOSING
98s     Twilio            Transmits audio     CLOSING
99s     Caller            Hears confirmation  COMPLETE
100s    Caller            Hangs up           ENDED
────────────────────────────────────────────────────────────

Average booking call: 90-120 seconds
```

---

## System Uptime & Dependencies

### Critical Path

```
For successful call:
├─ Twilio service MUST be up
├─ Vapi service MUST be up
├─ Vapi Twilio integration MUST be connected
├─ Webhook URL MUST be reachable
└─ Caller's phone MUST have signal

For successful booking:
├─ Make.com MUST be running
├─ Airtable API MUST be accessible
├─ API credentials MUST be valid
└─ Airtable base MUST be available
```

### Redundancy & Fallback

```
If Make.com fails:
├─ Airtable record not created
├─ Agent still confirms booking to caller
├─ Manual intervention needed to record appointment
└─ Recommend caller call back during business hours

If Vapi connection drops:
├─ Caller hears silence
├─ Twilio reverts to default behavior (voicemail)
└─ Manual receptionist can pick up
```

---

**Last Updated**: June 2026
**Version**: 1.0
