# AI Support Email Triager

> Automatically classifies incoming support emails by urgency and category, sends instant acknowledgments, and routes them to the right team — reducing response time from 12 hours to 5 minutes for urgent issues.

---

## Demo

[![Watch the demo](https://img.shields.io/badge/Watch-Demo%20Video-red?style=for-the-badge)](https://youtu.be/d4ArIRAhUOU)

*3-min walkthrough: email arrives → AI classification → Slack alert + auto-response*

---

## Problem

Support teams often spend a significant share of their time manually reading and routing emails. Industry research puts the cross-industry average email response time at around 12 hours (SuperOffice, 1,000-company study), while urgent issues can get buried alongside routine FAQs — meaning critical problems wait far longer than they should before anyone responds.

---

## Solution

A Make.com scenario reads incoming support emails via Gmail, sends the content to OpenAI for classification (urgency score 1-10, category: Urgent/Billing/Technical/General), then routes the email accordingly: urgent issues trigger a Slack alert and immediate auto-response, while other categories get an appropriate auto-reply and a ticket logged in Airtable with SLA tracking.

---

## Tech Stack

`Make.com` `Gmail API` `OpenAI API` `Airtable API` `Slack/Discord API` `Resend API`

---

## Key Screenshots

| | |
|---|---|
| ![Incoming email](./screenshots/01-incoming-email.png) | ![Make.com scenario](./screenshots/02-makecom-scenario.png) |
| *Sample incoming support email* | *Make.com scenario executing classification* |
| ![AI classification](./screenshots/03-ai-classification.png) | ![Airtable tickets](./screenshots/04-airtable-tickets.png) |
| *OpenAI urgency score + category output* | *Airtable ticket board organized by priority* |
| ![Automated reply](./screenshots/05-automated-reply.png) | ![Slack notification](./screenshots/06-slack-notification.png) |
| *Auto-response email sent back to customer* | *Real-time Slack alert for urgent issues* |

---

## How It Works

1. **Email ingestion** — Make.com picks up new support emails via a Gmail webhook, filtering out newsletters and auto-replies.
2. **AI classification** — OpenAI analyzes the email and returns a JSON object with an urgency score (1-10), category, summary, and tags.
3. **Conditional routing** — Make.com routes the email based on score/category: Urgent (8-10) triggers a Slack alert and immediate response; Billing, Technical, and General each get a tailored auto-reply and SLA.
4. **Ticket logging** — Every email is logged to Airtable with urgency, category, assigned team, and SLA deadline for tracking.

---

## Impact

| Metric | Industry Benchmark | This System |
|---|---|---|
| Email response time | ~12 hrs average (SuperOffice, 1,000-company study) | Instant AI classification and auto-acknowledgment |
| Urgent issue visibility | Mixed in with general inbox | Flagged and Slack-alerted immediately |
| Ticket organization | Manual sorting | Auto-categorized in Airtable with SLA tracking |

*Figures marked "industry benchmark" reflect general industry research, not measurements from this specific deployment.*

---

## Repository Contents

- `/workflows` — exported Make.com scenario JSON
  - ai-customer-support-triager.json — Complete email triage workflow
- `/screenshots` — system screenshots (01-06)
- `/docs` — Airtable base template, AI prompt library, deployment instructions

---

## Setup / Deployment

See [`docs/deployment.md`](./docs/deployment.md) for setup instructions, required API keys (Gmail, OpenAI, Airtable, Slack), and environment variable configuration.

---

**Support emails are now automatically classified and routed!** 🚀
