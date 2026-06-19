# Post-Sale Client Onboarding Automation

> Automates the entire post-sale client setup process from intake form to project kickoff scheduling. Replaces 3-4 hours of manual coordination work with a fully automated 10-minute workflow.

---

## Demo

[![Watch the demo](https://img.shields.io/badge/Watch-Demo%20Video-red?style=for-the-badge)](https://youtu.be/2DETzKrqQvY)

*3-min walkthrough: problem → live system run → results*

---

## Problem

Post-sale onboarding typically takes 3-4 hours of manual work: intake forms, project board setup, kickoff scheduling, and confirmation emails. This process is repetitive, error-prone, and delays client starts.

---

## Solution

An n8n workflow that reads intake forms, automatically creates a Trello board with project structure, schedules the kickoff call on Google Calendar, and sends confirmation emails via Resend — all without manual intervention.

---

## Tech Stack

`n8n` `Google Forms` `Trello API` `Google Calendar` `Resend API`

---

## How It Works

1. **Form submission** — Client submits intake form with project details
2. **Webhook trigger** — n8n receives form data
3. **Board creation** — Trello board automatically created with lists (To Do, In Progress, Done)
4. **Calendar scheduling** — Kickoff meeting auto-scheduled on Google Calendar
5. **Confirmation sent** — Client receives confirmation email with Trello link + calendar invite

---

## Impact

| Metric | Before (Manual) | This System |
|---|---|---|
| Onboarding time | 3-4 hours | 10 minutes (automated) |
| Manual work required | High | Zero |
| Consistency | Varies | 100% consistent |

---

## Repository Contents

- `/docs` — deployment guide, troubleshooting, Google Form template

---

## Setup / Deployment

See [`docs/deployment.md`](./docs/deployment.md) for complete setup instructions.

---

**Onboarding is now fully automated!** 🚀
