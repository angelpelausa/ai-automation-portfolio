# Competitor & Market Monitoring

> Scrapes competitor websites daily, analyzes changes with AI, and delivers a briefing to Slack — automating market intelligence that would take your team hours to manually compile.

---

## Problem

Tracking competitor pricing, feature changes, and market positioning manually is time-consuming and reactive. Teams miss important shifts until it's too late. Daily monitoring requires hours of manual work that doesn't scale.

---

## Solution

A Make.com scenario that scrapes 4 competitor sites daily using Apify, sends the data to Claude for analysis, and delivers an AI-generated briefing to Slack with key insights, price changes, and strategic recommendations.

---

## Tech Stack

`Make.com` `Apify Web Scraper` `Claude AI` `Slack API` `Airtable API`

---

## Key Screenshots

| | |
|---|---|
| ![Competitor website](./screenshots/01-competitor-website.png) | ![Make scenario](./screenshots/02-make-scenario.png) |
| *Competitor website being monitored* | *Make.com scenario executing scrape* |
| ![Claude analysis](./screenshots/03-claude-analysis.png) | ![Slack briefing](./screenshots/04-slack-briefing.png) |
| *Claude AI analysis with insights* | *Daily morning briefing in Slack* |

---

## How It Works

1. **Daily scrape** — Make.com triggers Apify scraper at scheduled time
2. **Data collection** — Apify crawls 4 competitor sites, extracts pricing & features
3. **AI analysis** — Claude analyzes changes, detects trends, generates insights
4. **Slack briefing** — Automated message posted to #market-intel with summary
5. **Airtable logging** — All data stored for historical tracking and trend analysis

---

## Competitors Monitored

- Asana (asana.com/pricing)
- Linear (linear.app/pricing)
- Monday.com (monday.com/pricing)
- Notion (notion.so/pricing)

---

## Impact

| Metric | Before | After |
|---|---|---|
| Time to compile report | 2-3 hours/day | 0 (automated) |
| Update frequency | Weekly | Daily |
| Insight depth | Surface level | AI-analyzed trends |
| Cost | ~$0 labor hours | $4-15/month |

---

## Repository Contents

- `/workflows` — exported Make.com scenario JSON
- `/screenshots` — system screenshots (01-04)
- `/docs` — deployment guide, troubleshooting

---

## Setup / Deployment

See [`docs/deployment.md`](./docs/deployment.md) for setup instructions.

---

**Your competitive intelligence is now automated!** 🚀
