# Healthcare Voice Agent

> AI-powered phone agent for dental clinic that books, reschedules, and cancels appointments 24/7 — eliminating phone tag and after-hours missed calls.

---

## Problem

Dental clinics lose revenue to missed appointment calls. Patients call outside business hours and get voicemail. Manual call handling consumes staff time. No-shows increase because patients can't reach the clinic to reschedule.

---

## Solution

A Twilio + Vapi voice agent that answers incoming calls 24/7, understands patient needs in natural language, books/reschedules/cancels appointments in real-time, and logs everything to Airtable for the clinic staff.

---

## Tech Stack

`Twilio` `Vapi AI Voice` `Make.com` `Airtable API` `ISO 8601 Dates` `Asia/Manila Timezone`

---

## Key Screenshots

| | |
|---|---|
| ![Appointment booking](./screenshots/01-appointment-booking.png) | ![Patient record](./screenshots/02-patient-record.png) |
| *Make.com scenario: appointment booking workflow* | *Airtable patient record with appointment details* |
| ![Call logs](./screenshots/03-call-logs.png) | |
| *Call history and interaction logs* | |

---

## How It Works

1. **Patient calls clinic number** — Twilio receives the call
2. **Vapi AI answers** — Natural conversation in patient's language
3. **Intent recognition** — Vapi understands: book, reschedule, cancel, or ask questions
4. **Real-time booking** — Checks availability in Airtable, books appointment
5. **Confirmation** — Patient hears confirmation with date/time
6. **Logging** — Airtable updated with call details, appointment status
7. **Staff notification** — Make.com alerts clinic staff of new bookings

---

## Clinic Details

**Location:** Naga City, Bicol Region, Philippines  
**Hours:** Mon-Fri 9 AM - 5 PM (no weekends)  
**Timezone:** Asia/Manila (UTC+8)

---

## Services & Pricing (PHP)

| Service | Price Range |
|---------|------------|
| Checkup | ₱300 - ₱700 |
| Cleaning | ₱800 - ₱1,500 |
| Fillings | ₱1,000 - ₱2,500 |
| Extraction | ₱1,000 - ₱3,000 |
| Whitening | ₱3,000 - ₱8,000 |

---

## Key Features

- ✅ 24/7 voice answering
- ✅ Natural language understanding
- ✅ Real-time appointment booking
- ✅ Automatic rescheduling
- ✅ Cancellation handling
- ✅ Multi-language support
- ✅ Auto-confirmation emails
- ✅ Clinic staff notifications

---

## Impact

| Metric | Before | After |
|--------|--------|-------|
| After-hours calls missed | 100% | 0% |
| Manual call handling time | 2-3 hrs/day | ~15 min/day |
| Appointment confirmations | Manual | Automated |
| No-show rate | High | Reduced |

---

## Repository Contents

- `/voice-agent-config` — Vapi voice agent configuration
- `/twilio-setup` — Phone number & routing setup
- `/make-workflows` — Appointment booking automation
- `/screenshots` — system screenshots (01-03)
- `/docs` — deployment guide, troubleshooting

---

## Setup / Deployment

See [`docs/deployment.md`](./docs/deployment.md) for complete setup instructions.

---

**Your clinic now has a 24/7 appointment assistant!** 🚀
