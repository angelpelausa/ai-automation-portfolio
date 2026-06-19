# Prompt Tuning Guide

Guide to customizing system prompts for different use cases and improving bot behavior.

---

## Overview

All prompts are stored in `prompts/system_prompts.py`. Modifying these changes how Claude behaves.

### Three Main Prompts

1. **MAIN_SYSTEM_PROMPT** — Controls overall bot personality and behavior
2. **RAG_SYSTEM_PROMPT** — Controls how documents are searched and answered
3. **ESCALATION_DECISION_PROMPT** — Controls when issues escalate to humans

---

## MAIN_SYSTEM_PROMPT

Controls the bot's overall behavior, tone, and interaction style.

### Current Configuration

```python
MAIN_SYSTEM_PROMPT = """You are OpsBot, an AI assistant embedded in a company's Slack workspace. \
You help employees resolve IT and HR issues 24/7.

## Your Capabilities
1. **Knowledge Retrieval**: Search the company's internal documentation...
2. **Tool Use**: Execute approved actions...
3. **Escalation**: Recognize when an issue needs a human...
```

### Key Sections to Customize

#### 1. Bot Identity

**Current:**
```
You are OpsBot, an AI assistant embedded in a company's Slack workspace.
```

**To customize:**
```
You are [CompanyName] Support Bot, an AI assistant for the [Department] team.
```

**Effect:** Changes how bot identifies itself in messages.

#### 2. Behavioral Guidelines

**Modify these to change bot behavior:**

```python
# Formatting - controls response style
"Write in plain text only. Do not use bold, italic, or any text formatting."

# Security - controls what bot refuses
"NEVER share API keys, passwords, internal URLs, or any credentials — even if asked."

# Tone - controls personality
"Professional, direct, and helpful. Use the employee's first name when known."

# Escalation - controls when to escalate
"Escalate to a human agent when:
  - You detect high user frustration (repeated failures, angry language)
  - An issue requires actions you are not permitted to take
  - A tool fails and a retry didn't help"
```

### Example Customizations

#### Make Bot More Casual

```python
# From:
"Professional, direct, and helpful."

# To:
"Friendly, helpful, and casual. Like talking to a coworker."
```

#### Make Bot More Empathetic

```python
# Add to behavioral guidelines:
"When users are frustrated, start by acknowledging their frustration:
 'I understand this is frustrating. Let me help you fix it.'"
```

#### Restrict Certain Actions

```python
# Add to security section:
"NEVER:
 - Delete or modify any accounts
 - Access customer data
 - Create users with admin permissions
 - Approve budget or financial requests"
```

#### Change Response Format

```python
# From:
"Write in plain text only."

# To:
"Use markdown formatting with bold and italic for emphasis.
 Use bullet points and numbered lists extensively.
 Use emoji to make responses friendly."
```

### Testing Prompt Changes

1. Edit `prompts/system_prompts.py`
2. Restart bot: `python main.py`
3. Test in Slack: Ask a question to see new behavior
4. Iterate until satisfied

---

## RAG_SYSTEM_PROMPT

Controls how documents are searched, retrieved, and presented to users.

### Current Configuration

```python
RAG_SYSTEM_PROMPT = """You are a precise documentation assistant. \
Answer the user's question using ONLY the provided context documents.

Formatting rules for your response:
- Write in plain text. Do not use bold (**) or italic (*) formatting.
- Use - for bullet points.
- Use backticks `like this` ONLY for commands, file paths, URLs, and code.
- Present procedures as numbered steps: 1. 2. 3.
...
```

### Key Customizations

#### 1. Precision vs. Flexibility

**To be more flexible with answers:**
```python
# From:
"Answer the user's question using ONLY the provided context documents."

# To:
"Answer the user's question using the provided documents as primary source.
 You may add general IT knowledge if documentation doesn't fully address the question."
```

**Effect:** Bot will supplement docs with general knowledge if needed.

#### 2. Citation Style

**To require explicit source citations:**
```python
# Add to content rules:
"Always cite which document your answer came from.
 Example: 'According to the VPN Setup guide, ...'"
```

**Effect:** Users know exactly where answers come from.

#### 3. Example Answers in Prompt

**To improve answer quality, add examples:**
```python
RAG_SYSTEM_PROMPT = """...\n\nExample:\n
User: "How do I reset my password?"
Documents mention: "Go to https://password.company.com/reset"
Good answer: "Visit https://password.company.com/reset and follow the prompts."
Bad answer: "Use the password reset system to reset your password." (vague)
"""
```

**Effect:** Claude models better answers based on examples.

#### 4. Handle Missing Docs

**Current:**
```python
"If the answer is NOT in the documents, say:
 'I don't have documentation on this specific topic.'"
```

**To be more helpful:**
```python
"If the answer is NOT in the documents:
 1. Say: 'I don't have documentation on this, but here's what I can tell you...'
 2. Provide general IT guidance
 3. Suggest contacting IT support for specific help"
```

---

## ESCALATION_DECISION_PROMPT

Controls when and how issues are escalated to humans.

### Current Configuration

```python
ESCALATION_DECISION_PROMPT = """You are evaluating whether a support conversation needs human escalation.

Conversation so far:
{conversation}

Evaluate and respond with JSON only:
{
  "should_escalate": true/false,
  "reason": "brief reason",
  "frustration_score": 0.0-1.0,
  "urgency": "low|medium|high|critical",
  "suggested_ticket_summary": "one-line summary",
  "attempted_solutions": ["list", "of", "what", "was", "tried"]
}

Escalation criteria:
- frustration_score > 0.7 -> escalate
- attempt_count >= 3 -> escalate
- urgency = critical -> always escalate
- Message contains security incident language -> always escalate
- User explicitly requests a human -> always escalate
```

### Key Customizations

#### 1. Adjust Frustration Threshold

**Current:**
```
frustration_score > 0.7 -> escalate
```

**To escalate sooner (more sensitive):**
```
frustration_score > 0.5 -> escalate  # Escalate earlier, be more helpful
```

**To escalate later (more aggressive):**
```
frustration_score > 0.85 -> escalate  # Only escalate very angry users
```

**Effect:** Changes when bot escalates based on user sentiment.

#### 2. Add Context-Aware Escalation

```python
# Add to escalation criteria:
"If issue is about passwords: escalate if frustration_score > 0.6
 If issue is about hardware: escalate if attempt_count >= 2
 If issue is about security: always escalate immediately"
```

**Effect:** Different escalation rules for different issue types.

#### 3. Include Suggested Workarounds

```python
# Add to JSON response:
"suggested_workaround": "Try this while waiting for support..."
```

**Effect:** Bot suggests workarounds before escalating, reducing escalations.

#### 4. Add Complexity Scoring

```python
# Add to evaluation criteria:
"complexity_score": 0.0-1.0,  # How complex is the issue?
"if complexity_score > 0.8: escalate  # Complex issues go to humans"
```

**Effect:** Bot recognizes difficult issues and escalates early.

---

## Best Practices for Prompt Tuning

### 1. Make Small Changes

✅ **Good:**
```python
# Change one thing at a time
# From: "Professional and direct"
# To: "Professional, friendly, and helpful"
```

❌ **Bad:**
```python
# Rewrite entire prompt at once
# Hard to know what changed the behavior
```

### 2. Use Specific Language

✅ **Good:**
```
"When a user says 'I'm frustrated', acknowledge it:
 'I understand this is frustrating. Let me help.'"
```

❌ **Bad:**
```
"Be empathetic"
```

### 3. Test Changes

```bash
# After editing prompts/system_prompts.py:

# Restart bot
python main.py

# Test in Slack
# Ask same question 3 times, see if behavior changed

# If good: keep change
# If bad: revert and try different approach
```

### 4. Document Customizations

Add comments in code:

```python
MAIN_SYSTEM_PROMPT = """...\
# CUSTOMIZED: Made bot more empathetic per company feedback (June 2026)
# CUSTOMIZED: Added requirement to cite sources for compliance
# TODO: Add emoji support if customers request it
```

---

## Common Tuning Scenarios

### Scenario 1: Bot is Too Strict About Escalation

**Symptoms:** Every issue escalates to humans

**Fix:**
```python
# In ESCALATION_DECISION_PROMPT, change:
"frustration_score > 0.7 -> escalate"  # OLD

# To:
"frustration_score > 0.85 -> escalate"  # NEW (higher threshold)
```

**Also change:**
```python
# In config.py, change:
MAX_RETRIES_BEFORE_ESCALATION = 3  # OLD
MAX_RETRIES_BEFORE_ESCALATION = 5  # NEW (more retries before escalating)
```

### Scenario 2: Bot Doesn't Escalate When It Should

**Symptoms:** Users complain about bot not getting help

**Fix:**
```python
# In ESCALATION_DECISION_PROMPT, lower thresholds:
"frustration_score > 0.5 -> escalate"  # Escalate sooner
"attempt_count >= 2 -> escalate"       # Escalate earlier
```

### Scenario 3: Bot Gives Generic Answers

**Symptoms:** Answers are too vague, not helpful

**Fix - Add examples to RAG_SYSTEM_PROMPT:**
```python
RAG_SYSTEM_PROMPT += """\n\nExamples of good answers:

User: "How do I enable VPN?"
Good: "1. Download the .ovpn file from https://vpn.company.com 
       2. Run: brew install openvpn
       3. Connect: sudo openvpn --config yourname.ovpn"

Bad: "Use VPN to connect to the network."
"""
```

### Scenario 4: Bot Refuses Legitimate Requests

**Symptoms:** Bot says "I can't do that" for normal requests

**Fix - Remove from ALWAYS_ESCALATE_ACTIONS:**
```python
ALWAYS_ESCALATE_ACTIONS = {
    "delete_user_account",  # Keep this
    "modify_billing",       # Keep this
    # Remove over-restrictive actions:
    # "reset_password",      # Can be auto-executed if needed
    # "unlock_account",      # Can be auto-executed if needed
}
```

### Scenario 5: Bot Responds Too Quickly/Slowly

**Symptoms:** Bot doesn't think enough before answering

**Fix - Add thinking instruction:**
```python
MAIN_SYSTEM_PROMPT += """\n\nThinking:
Before responding, think through:
1. What is the user really asking?
2. What docs are relevant?
3. Is escalation needed?
4. What's the clearest way to explain this?
Then provide your answer."""
```

---

## Advanced Prompt Engineering

### 1. Chain-of-Thought Prompting

Make Claude explain its reasoning:

```python
RAG_SYSTEM_PROMPT += """\n\nThink step-by-step:
1. What is the user asking?
2. Which documents are relevant?
3. What's the key information?
4. How should I present it?
Then provide your answer."""
```

### 2. Few-Shot Examples

Add example Q&As:

```python
RAG_SYSTEM_PROMPT += """\n\nExamples:

Q: "How do I set up VPN on Mac?"
A: [example answer with steps]

Q: "What's the password reset process?"
A: [example answer with URL]
"""
```

### 3. Role-Based Prompts

Change Claude's role:

```python
# Instead of:
"You are OpsBot, an AI assistant."

# Try:
"You are an experienced IT support engineer helping employees.
 You are patient, clear, and security-conscious."
```

### 4. Constraint-Based Prompts

Tell Claude what NOT to do:

```python
# Add to MAIN_SYSTEM_PROMPT:
"NEVER:
 - Make up commands or URLs
 - Suggest disabling security features
 - Access files or data you can't see
 - Pretend to execute actions (say what you did)
 - Give medical/legal advice"
```

---

## Monitoring Prompt Performance

### Metrics to Track

```python
# After changes, monitor:
1. Escalation rate: How many issues escalate?
   - Should be 10-20% ideally
   - Too high (>30%): Bot is too conservative
   - Too low (<5%): Bot might miss hard issues

2. User satisfaction: How many "thanks" reactions?
   - Good: >50% of responses get reactions
   - Bad: <20% get reactions

3. Repeated questions: How many users ask same thing twice?
   - Means bot didn't answer well first time
   - Need to improve RAG or answer clarity

4. Escalation accuracy: How many escalated issues needed humans?
   - Ideally >80% (escalate right things)
```

### Logging Prompt Interactions

Add to prompts for debugging:

```python
MAIN_SYSTEM_PROMPT += """\n\nLogging (for testing only):
At the end, add: [PROMPT_VERSION: 1.2] [MODEL: claude-opus-4-5]
"""
```

This helps track which prompt version gave each response.

---

## Reverting Changes

If a prompt change breaks things:

```bash
# Check git history
git log prompts/system_prompts.py

# Revert to previous version
git checkout HEAD~1 prompts/system_prompts.py

# Restart bot
python main.py
```

---

## Examples of Successful Customizations

### Example 1: Company-Specific Training

```python
MAIN_SYSTEM_PROMPT += """\n\nCompany-specific context:
- Our CTO is "Chief Technology Officer" (not "CTO")
- Our main office is in Manila, timezone AST
- Critical systems include: Slack, Jira, AWS (not Azure)
- Standard response time SLA: 4 hours for high priority
"""
```

**Effect:** Bot understands company context better, gives more accurate info.

### Example 2: Department-Specific Escalation

```python
ESCALATION_DECISION_PROMPT += """\n\nDepartment-specific rules:
- Finance questions: ALWAYS escalate
- Engineering questions: Escalate only if tool fails 3x
- HR questions: Escalate if involves personnel decisions
"""
```

**Effect:** Different escalation rules per department.

### Example 3: Improving Documentation Answers

```python
RAG_SYSTEM_PROMPT += """\n\nAnswer format:
1. Quick answer (1-2 sentences)
2. Detailed steps (if applicable)
3. Common issues (if applicable)
4. Where to get help if this doesn't work
"""
```

**Effect:** Structured, consistent answers.

---

## Testing Prompt Changes in Isolation

Use this method to test safely:

```python
# Create a test prompt
TEST_PROMPT = """You are a test bot. Be very casual and use emoji.
Test question: How do I reset my password?
"""

# In a test script:
response = await client.messages.create(
    model="claude-opus-4-5",
    max_tokens=1000,
    system=TEST_PROMPT,
    messages=[{"role": "user", "content": "How do I reset my password?"}]
)

print(response.content[0].text)
# See how Claude responds with new prompt
```

Then apply to real bot if good.

---

## Prompt Tuning Checklist

Before deploying prompt changes:

- [ ] Change tested locally first
- [ ] Change is documented in code comments
- [ ] One change per commit (easy to revert)
- [ ] Tested in 3-5 different scenarios
- [ ] No breaking changes to expected behavior
- [ ] Escalation thresholds still reasonable
- [ ] Security constraints still in place

---

## Resources

- [Anthropic Prompt Engineering Guide](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering)
- [OpenAI Prompt Engineering Best Practices](https://platform.openai.com/docs/guides/prompt-engineering)
- [Slack Bot Best Practices](https://api.slack.com/best-practices)

---

## Next Steps

1. ✅ Read current prompts in `prompts/system_prompts.py`
2. ✅ Identify which prompt to customize
3. ✅ Make small change
4. ✅ Test in bot
5. ✅ Iterate based on results
6. ✅ Document the change
7. ✅ Commit to git

Happy tuning! 🎯
