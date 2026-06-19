# AI Lead Scoring & Auto-Response System

> Automates lead triage with AI scoring (1-10) and category classification (Hot/Warm/Cold), sending a personalized response within minutes of submission instead of relying on manual follow-up.

---

## Demo

[![Watch the demo](https://img.shields.io/badge/Watch-Demo%20Video-red?style=for-the-badge)](https://youtu.be/gCO4bWeJhQI)

*3-min walkthrough: form submission → AI scoring → email response*

---

## Problem

Industry research consistently finds that the average B2B lead response time is around 47 hours, while leads contacted within 5 minutes convert significantly better than those contacted even 30 minutes later (Forbes / InsideSales.com Lead Response Management studies). Without automated prioritization, sales reps often spend time on low-value leads while higher-value ones go unanswered.

---

## Solution

A lead capture form feeds into a Make.com scenario that scores each lead with OpenAI (1-10 scale), categorizes it as Hot, Warm, or Cold, sends a personalized email response immediately based on that category, and logs the lead into Airtable with Kanban, Timeline, and Table views for the sales team.

---

## Tech Stack

`Make.com` `Next.js 14` `TypeScript` `OpenAI API` `Airtable API` `Resend API` `Slack Webhooks`

---

## Key Screenshots

| | |
|---|---|
| ![Make.com scenario](./screenshots/01-makecom-scenario.png) | ![AI scoring](./screenshots/02-ai-scoring.png) |
| *Make.com workflow executing in real time* | *OpenAI output: score + Hot/Warm/Cold category* |
| ![Airtable](./screenshots/03-airtable.png) | ![Slack notification](./screenshots/04-slack-notification.png) |
| *Airtable with lead status and scores* | *Real-time Slack alert for hot leads* |

---

## How It Works

1. **Lead submission** — A visitor submits the Next.js form with validated contact and intent details.
2. **AI scoring** — Make.com sends the lead data to OpenAI, which returns a 1-10 score and a Hot/Warm/Cold category.
3. **Conditional routing** — Based on score and category, Make.com selects the matching email template and Slack notification path.
4. **Logging & response** — The lead is logged to Airtable (with timestamps and category) and a personalized email is sent via Resend within minutes.

---

## Impact

| Metric | Industry Benchmark | This System |
|---|---|---|
| Lead response time | ~47 hrs average (Forbes / InsideSales.com) | Minutes from submission |
| Lead tracking | Manual spreadsheets / inbox | Centralized Airtable base with Kanban, Timeline, and Table views |
| Lead prioritization | Manual, often first-come-first-served | AI-scored and categorized automatically |

*Figures marked "industry benchmark" reflect general industry research, not measurements from this specific deployment.*

---

## Repository Contents

- `/scenarios` — exported Make.com scenario JSON
- `/frontend` — Next.js lead capture form and dashboard
- `/screenshots` — system screenshots (01-04)
- `/docs` — Airtable base template, API integration guide, deployment instructions

---

## Setup / Deployment

See [`docs/deployment.md`](./docs/deployment.md) for setup instructions, required API keys (OpenAI, Airtable, Resend, Slack), and environment variable configuration.

---

**Your leads are now scored and responded to automatically!** 🚀
