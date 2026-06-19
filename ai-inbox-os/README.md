# AI Inbox OS

> Real-time AI email triage system that analyzes incoming messages, generates daily briefings, and auto-cleans old spam — turning email management from manual to automated.

---

## Demo

Real-time Telegram alerts for urgent emails + daily AI-powered briefings.

---

## Problem

Email management consumes significant daily time. Inboxes fill with mixed-priority messages, routine emails get the same attention as urgent ones, and spam/subscription cleanup is manual and tedious. Without intelligent organization, critical emails can be buried among routine notifications.

---

## Solution

An AI-powered inbox system built with Make.com and Claude that watches your Gmail inbox in real-time. Every email is analyzed for urgency, category, and sentiment, then automatically labeled and stored in Airtable. A daily 8 AM briefing via Telegram summarizes yesterday's emails with key insights. At 2 AM, old spam and subscriptions are automatically cleaned up.

---

## Tech Stack

`Make.com` `Gmail API` `Claude AI (Haiku)` `Airtable` `Telegram` `Pinecone (optional)`

---

## Key Screenshots

| | |
|---|---|
| ![Telegram alert](./screenshots/00-telegram-alert.png) | ![Telegram briefing 1](./screenshots/01-telegram-briefing.png) |
| *Real-time alert for urgent emails* | *Daily briefing part 1: inbox summary & priorities* |
| ![Telegram briefing 2](./screenshots/02-telegram-briefing.png) | ![Telegram briefing 3](./screenshots/03-telegram-briefing.png) |
| *Daily briefing part 2: opportunities & finance* | *Daily briefing part 3: workload & recommendations* |
| ![Draft reply](./screenshots/04-draft-reply.png) | ![Airtable emails](./screenshots/05-airtable-emails.png) |
| *Sample AI-generated draft reply to email* | *Airtable Emails table with AI analysis & categories* |
| ![Gmail labels](./screenshots/06-gmail-labels.png) | ![Airtable contacts](./screenshots/07-airtable-contacts.png) |
| *Gmail auto-applied labels per AI category* | *Contacts table tracking relationships & interactions* |

---

## How It Works

1. **Real-time processing** — Every 5 minutes, Make.com checks for new unread emails and analyzes them with Claude (categorization, urgency, sentiment).
2. **Automatic labeling** — Based on AI analysis, emails are labeled in Gmail (Leads, Needs Action, Follow Up, Spam, etc.).
3. **Data storage** — Email content, AI analysis, and contact info are stored in Airtable for historical tracking.
4. **Smart cleanup** — At 2 AM daily, emails 3+ days old categorized as Spam/Subscriptions are automatically deleted.
5. **Daily briefing** — At 8 AM, Claude generates an executive summary of yesterday's emails with key metrics and trends, sent via Telegram.

---

## Impact

| Metric | Before (Manual) | This System |
|---|---|---|
| Email triage time | 30-60 min/day manual | Automated, ~5 min delay |
| Inbox organization | Manual folders/stars | AI-categorized with labels |
| Spam management | Manual deletion | Auto-cleaned nightly |
| Email insights | None | Daily briefing with metrics |

*"Before" figures describe typical manual email management.*

---

## Repository Contents

- `/scenarios` — exported Make.com scenarios (3 scenarios: real-time, daily briefing, cleanup)
- `/screenshots` — system screenshots (00-07)
- `/docs` — Airtable setup guide, Telegram bot setup, Claude prompt reference

---

## Setup / Deployment

See [`docs/deployment.md`](./docs/deployment.md) for setup instructions, required API keys (Gmail, Claude, Airtable, Telegram), and detailed configuration steps.
