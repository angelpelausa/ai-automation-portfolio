# Deployment Guide
## Healthcare Voice Agent - System Setup Overview

This guide provides an overview of deploying the Healthcare Voice Agent. For detailed setup instructions for each component, see the individual guides below.

---

## Prerequisites

Before starting, ensure you have:

- Active Twilio account (https://www.twilio.com)
- Active Vapi account (https://www.vapi.ai)
- Active Make.com account (https://www.make.com)
- Active Airtable account (https://airtable.com)
- Basic understanding of API keys and webhooks

**Estimated Total Setup Time**: 60-90 minutes

---

## Setup Order

Follow these guides in the order listed below:

### 1. Airtable Setup
**Guide**: `airtable-schema.md`

Set up your database foundation first. This creates the structure where all appointments will be stored.

**Time**: 10-15 minutes

**Deliverables**:
- Airtable Base created
- Appointments table with proper schema
- Personal Access Token generated
- Base ID and Table ID saved

---

### 2. Twilio Configuration
**Guide**: `twilio-setup-guide.md`

Configure your phone number and incoming call routing to Vapi.

**Time**: 15-20 minutes

**Deliverables**:
- Active phone number
- Webhook configured
- Account SID and Auth Token saved

---

### 3. Vapi Agent Setup
**Guide**: `vapi-setup-guide.md`

Create and configure the voice agent with system prompt, tools, and integrations.

**Time**: 20-30 minutes

**Deliverables**:
- Voice assistant created
- System prompt configured
- Tools configured (book, cancel, reschedule)
- Twilio integration linked
- Assistant ID saved

---

### 4. Make.com Automation
**Guide**: `make-automation.md`

Create the workflow that connects all components and automates appointment recording.

**Time**: 15-20 minutes

**Deliverables**:
- Scenario created
- All modules connected
- Webhook URLs configured
- Automation activated

---

## Testing

After completing all setup steps:

1. Call your Twilio phone number
2. Request a new appointment
3. Provide required information
4. Verify appointment appears in Airtable within seconds
5. Test cancellation and rescheduling flows

See individual guides for detailed testing procedures.

---

## Troubleshooting

For issues during setup, refer to the troubleshooting section in the relevant guide:

- Phone routing issues → `twilio-setup-guide.md`
- Voice agent not responding → `vapi-setup-guide.md`
- Appointments not recording → `airtable-schema.md`
- Automation not triggering → `make-automation.md`

---

## Quick Reference

**Airtable Credentials**
- Personal Access Token: [SAVE HERE]
- Base ID: [SAVE HERE]

**Twilio Credentials**
- Account SID: [SAVE HERE]
- Auth Token: [SAVE HERE]
- Phone Number: [SAVE HERE]

**Vapi Credentials**
- Assistant ID: [SAVE HERE]
- API Key: [SAVE HERE]

**Make.com**
- Scenario URL: [SAVE HERE]

---

**Last Updated**: June 2026
**Version**: 1.0
