# Slack Ops Agent

> AI-powered IT/HR helpdesk bot embedded in Slack that answers employee questions from knowledge bases, executes approved actions, and escalates complex issues to humans.

---

## Problem

Support teams manually handle routine employee questions about VPN setup, password resets, policies, and general IT/HR inquiries. Without automation, these repetitive questions consume support bandwidth while employees wait for responses during business hours and get no help after hours.

---

## Solution

A Python-based Slack bot powered by Claude that operates 24/7. It retrieves relevant answers from local documentation using RAG (Retrieval-Augmented Generation), executes approved actions (password resets, create channels, etc.) with proper confirmation gates, and intelligently escalates complex issues to humans via Jira. All actions are logged for security and compliance.

---

## Tech Stack

`Python 3.11` `Slack Bolt` `Claude Opus 4.5` `Pinecone` `OpenAI Embeddings` `Jira REST API` `APScheduler` `Docker`

---

## Key Screenshots

| | |
|---|---|
| ![Slack conversation](./screenshots/01-slack-conversation.png) | ![RAG search results](./screenshots/02-rag-results.png) |
| *Bot answering VPN setup question in Slack* | *Knowledge base retrieval with citations* |
| ![Jira escalation](./screenshots/03-jira-escalation.png) | ![On-call alerts](./screenshots/04-oncall-alerts.png) |
| *Automatic escalation creating Jira ticket* | *On-call team alerts for critical issues* |

---

## How It Works

1. **Message received** — Employee asks question in Slack.
2. **RAG search** — Bot embeds the query and searches Pinecone for relevant documentation.
3. **Answer generation** — Claude generates a response with citations from the knowledge base.
4. **Tool routing** — If the question requires an action (password reset, channel creation), Claude determines the appropriate tool.
5. **Confirmation & execution** — Bot asks for confirmation before executing sensitive actions.
6. **Escalation** — If the issue is complex or requires human judgment, bot creates a Jira ticket and notifies the team.
7. **Audit logging** — All security-sensitive actions are logged to the audit channel.

---

## Impact

| Metric | Before (Manual) | This System |
|---|---|---|
| Support availability | 9 AM–5 PM weekdays only | 24/7 instant responses |
| Response time | Hours to days | Seconds to minutes |
| Routine question handling | Manual support time | Automated, zero human cost |
| Knowledge discoverability | Scattered docs/email | Centralized, AI-searchable |

*"Before" figures describe typical manual support desk operations.*

---

## Repository Contents

- `/knowledge_base` — local markdown documentation files (VPN, password reset, policies, etc.)
- `/slack_handlers` — message, action, and event handlers
- `/agents` — RAG agent, function calling agent, escalation logic
- `/tools` — Slack tools, Jira tools, auth tools, search tools
- `/vector_db` — Pinecone setup, document loader, embedding wrapper
- `/screenshots` — system screenshots (01-04)
- `/docs` — setup guide, configuration reference, troubleshooting

---

## Setup / Deployment

See [`docs/deployment.md`](./docs/deployment.md) for full setup instructions, including Python environment, API keys (Slack, Claude, Pinecone, OpenAI, Jira), Docker deployment, and Render.com hosting options.
