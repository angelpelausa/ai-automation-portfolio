# Quote-to-Cash Automation Pipeline

> Automates the entire quote generation, contract creation, and approval workflow — converting a single form submission into a complete quote-to-contract process in minutes instead of days.

---

## Demo

[![Watch the demo](https://img.shields.io/badge/Watch-Demo%20Video-red?style=for-the-badge)](https://youtu.be/bgWba8jmZdY)

*3-min walkthrough: form submission → AI pricing → quote generation → email approval*

---

## Problem

Creating and sending quotes is a manual, time-consuming process. Sales teams spend 2-3 days per quote on: intake, pricing calculations, document creation, client review, and contract generation. This delays revenue recognition and frustrates clients waiting for responses.

---

## Solution

An n8n workflow that converts a single form submission into a complete quote → contract → approval workflow. Generates AI-priced quotes, creates Word documents, sends for review, and logs everything in Airtable — automating a process that normally takes 2-3 days.

---

## Tech Stack

`n8n` `Google Forms` `OpenAI API` `Google Docs API` `Google Drive` `Airtable API` `Resend API`

---

## How It Works

1. **Form submission** — Sales person or client submits form with service details, scope, timeline
2. **AI pricing** — OpenAI calculates pricing based on service type and quantity
3. **Quote generation** — n8n generates Google Doc quote with client name, pricing, terms
4. **PDF creation** — Document converted to PDF for professional delivery
5. **Email sent** — Quote emailed to client for review and approval
6. **Approval workflow** — Upon approval, contract is auto-generated and logged in Airtable

---

## Impact

| Metric | Before (Manual) | This System |
|---|---|---|
| Quote creation time | 2-3 days | 5 minutes |
| Manual work required | High (pricing, formatting) | Zero |
| Approval tracking | Email thread chaos | Centralized Airtable |
| Document consistency | Varies | 100% branded, consistent |

---

## Repository Contents

- `/docs` — deployment guide, troubleshooting, Google Docs template setup

---

## Setup / Deployment

See [`docs/deployment.md`](./docs/deployment.md) for complete setup instructions, required API keys (Google Workspace, OpenAI, Airtable), and environment variable configuration.

---

**Your quote-to-cash process is now fully automated!** 🚀
