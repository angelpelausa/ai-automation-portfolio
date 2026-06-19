# Claude Prompt Tuning Guide
## Optimizing AI Analysis for Competitor Intelligence

---

## Overview

This guide explains the two Claude prompts used in the automation and how to tune them for better results.

**Two separate Claude calls:**
1. **Claude #1 - Briefing Analysis** → Generates readable briefing for Slack
2. **Claude #2 - Data Structure** → Structures data as JSON for Airtable

Each handles a different task and has its own prompt.

---

## Claude #1: Briefing Analysis Prompt

### Current Prompt

```
You are a competitive intelligence analyst. Analyze competitor website data and extract information in professional format.

ALWAYS INCLUDE:
- Current pricing structure (plans and pricing) for each competitor
- Significant changes since last analysis (if available)

SIGNIFICANT CHANGES to report:
- Pricing changes (% increase/decrease)
- New product features or major updates
- New partnerships or integrations
- Leadership changes
- Market positioning shifts

Ignore: minor wording changes, design tweaks, grammatical fixes.

Format output with clear section headers and bullet points (use - for bullets). Professional tone, clean and readable.

Use this structure:

CURRENT PRICING STRUCTURE
- Competitor Name: Plan details and pricing
- [Repeat for each competitor]

CRITICAL CHANGES
- [Bullet point changes or "None detected"]

NEW FEATURES
- [Bullet point features or "None detected"]

PARTNERSHIPS
- [Bullet point partnerships or "None detected"]

STRATEGIC SIGNALS
- [Bullet point insights]

Keep concise and professional. Use bullet points with - for readability.
```

### When to Adjust This Prompt

**Symptom: Briefing is too generic/no actual changes reported**

Cause: Claude is being too conservative, reporting "None detected" for everything

Solution: Make the prompt more aggressive

```
Adjust to:
"ALSO INCLUDE subtle changes that signal strategy:
- Font size increases (higher emphasis on feature)
- Reordering of pricing tiers (priority change)
- New section headers on pricing page (new focus area)
- Removed testimonials/case studies (old messaging)
- Change in free trial length or conditions"
```

**Symptom: Too much noise/reporting minor things**

Cause: Claude reporting every tiny change

Solution: Make the prompt stricter

```
Adjust to:
"ONLY report changes that impact customers:
- Pricing changes >3% (ignore <3%)
- Completely new features (ignore feature descriptions rewording)
- Partnerships with known companies (ignore internal team moves)
- Major leadership departures (ignore new hires)"
```

**Symptom: Missing important features changes**

Cause: Claude focusing only on pricing

Solution: Emphasize features equally

```
Adjust to:
"Weight changes equally:
- PRICING CHANGES: Any % increase or decrease, new tier structures
- FEATURE CHANGES: Any new capability, removal of features, reorganization
- PARTNERSHIP NEWS: New integrations, partnerships, API announcements
- STRATEGY SIGNALS: Company direction/focus shifts"
```

### Testing Changes

To test prompt changes:

1. Copy new prompt into Claude #1 system message
2. Run scenario manually
3. Review Slack briefing output
4. Does it better match what you see on competitor sites?
5. If good, keep it; if not, refine further

---

## Claude #2: Data Structure Prompt

### Current Prompt

```
You are a data structuring specialist. Extract competitor data and format as clean JSON.

For EACH competitor in the data, create a JSON object with these exact fields:
- date: Today's date (YYYY-MM-DD format)
- competitor_name: Company name
- pricing: Pricing tiers and prices (plain text)
- features: Main product features (comma-separated)
- partnerships: Partnerships/integrations (or "None detected")
- leadership_changes: Leadership updates (or "None detected")
- key_metrics: Growth metrics, company scale (or "None detected")
- website_title: Page title from the website
- source_url: The URL you extracted from
- data_confidence_score: Your confidence this data is accurate (High/Medium/Low)
- raw_html: First 300 characters of page content

Output ONLY raw JSON array. NO markdown. NO backticks. NO "json" label. NO prose. Just the pure JSON array starting with [ and ending with ]
```

### When to Adjust This Prompt

**Symptom: JSON has extra text/markdown formatting**

Cause: Claude wrapping output in markdown code blocks

Solution: Make ending instruction even clearer

```
Add at end:
"CRITICAL: Do not include ```json or ``` or any backticks. Output ONLY the raw array."
```

**Symptom: Missing or incomplete fields**

Cause: Claude skipping fields or marking too many as "None detected"

Solution: Make field requirements explicit

```
Adjust to:
"For each competitor, ALWAYS include all 11 fields. Never omit a field.
If data unavailable, use: 'Not found in snapshot' (not 'None detected')
If text missing, extract from page title or URL"
```

**Symptom: Confidence scores always "Medium"**

Cause: Claude being overly cautious

Solution: Add scoring guidelines

```
Add:
"Data Confidence Score:
- High: You directly see pricing numbers, clear feature lists, or recent partnership announcements
- Medium: You infer features from product descriptions, or partnership is mentioned without details
- Low: Almost no direct data available, mostly guessing from company focus area"
```

**Symptom: Raw HTML field too long or too short**

Cause: Claude inconsistently capturing snippets

Solution: Specify exact requirements

```
Adjust to:
"raw_html: Extract EXACTLY 300 characters from the most relevant section of the page (pricing details preferred, otherwise page title). No editing. Just raw text."
```

### Testing Changes

1. Update Claude #2 system message
2. Run scenario manually
3. Check Airtable records created
4. Are all fields present and properly formatted?
5. Is JSON valid (copy into JSON validator)?

---

## Common Tuning Scenarios

### Scenario 1: You Want to Focus Only on Pricing Changes

**Problem:** Briefing mentions features, partnerships, etc. but you only care about prices

**Solution:**

Replace in Claude #1:
```
Old:
SIGNIFICANT CHANGES to report:
- Pricing changes (% increase/decrease)
- New product features or major updates
- New partnerships or integrations
- Leadership changes
- Market positioning shifts

New:
SIGNIFICANT CHANGES to report:
- Pricing changes (% increase/decrease ONLY)
- Price tier structure changes
- Free plan changes
- Enterprise pricing changes
- Discounting or promotional pricing

Ignore everything else: features, partnerships, leadership, positioning.
```

### Scenario 2: You Want to Catch Feature Launches

**Problem:** Missing when competitors launch new features

**Solution:**

Add to Claude #1:
```
FEATURE CHANGES include:
- Completely new capabilities (AI summarization, advanced analytics)
- Feature moved to lower tier (previously Pro, now included in Starter)
- Feature removed from tier (previously in all plans, now removed)
- New free tier features (expanding free offering)
- New automation or integrations
- New AI/ML capabilities
```

### Scenario 3: You Want Early Signals of Upcoming Changes

**Problem:** Only reactive alerts, want to predict competitor moves

**Solution:**

Add to Claude #1:
```
STRATEGIC SIGNALS (predictive):
- Hiring page shows recruiting for new team (signal of new product/feature)
- Blog suddenly mentions new focus area (strategic pivot coming)
- Pricing page UI overhaul (redesign often precedes major change)
- Removal of long-standing feature from marketing (deprecation signal)
- New "coming soon" or "beta" sections (unreleased features)
- Increased testimonials from specific industry (targeting new vertical)
```

### Scenario 4: You Work in Specific Vertical (e.g., Agencies)

**Problem:** Briefing mentions changes irrelevant to your use case

**Solution:**

Add to Claude #1:
```
AGENCY-SPECIFIC FOCUS:
- Pricing changes affecting multi-user/team accounts
- Team collaboration features
- White-label or custom branding options
- Client portal or external sharing features
- Permissions/access control updates
- Reporting or analytics for agencies
- Bulk operations or API improvements

Ignore: Solopreneur features, personal productivity features, consumer-focused updates.
```

---

## Advanced: Custom Field Extraction

If you want Claude #2 to extract additional fields for Airtable, add to the prompt:

### Example: Add "Hiring Signals" Field

```
In Claude #2 prompt, add to field list:
- hiring_signals: Evidence of new hiring or team expansion (or "No signals")

Then search competitor:
- Job postings on careers page
- LinkedIn company page showing recent hires
- "We're hiring" sections on website
- Growth metrics mentioning team expansion
```

### Example: Add "Free Trial Length" Field

```
Add field:
- free_trial_days: Number of days free trial offered (or "No trial")

Extract:
- Look for "Start free" or "Try free" sections
- Find duration: "14 days", "30 days", "Forever", etc.
- If not specified, mark as "Not specified"
```

Then update Airtable table with new fields, and update Make.com Airtable module to map these new fields.

---

## Monitoring Prompt Quality

### Weekly Quality Check

Run through this checklist:

1. **Accuracy**: Does briefing match what you see on actual competitor sites?
2. **Completeness**: Are all significant changes captured?
3. **False Positives**: Any wrong information or misinterpretations?
4. **False Negatives**: Did it miss something important?
5. **Tone**: Is it professional and actionable?

### Monthly Prompt Review

Compare briefing to what happened in market:
- Did Claude miss a competitor's major feature launch? (Adjust features detection)
- Did Claude report something that didn't happen? (Adjust confidence threshold)
- Are there patterns in what Claude misses? (Adjust specific sections)

### Scoring System

Rate each briefing 1-5:
```
5 = Perfect, caught all real changes, no false positives
4 = Very good, caught most changes, maybe 1 false positive
3 = Good, caught important changes, some noise
2 = Okay, missed important change or too much noise
1 = Poor, major misses or hallucinations
```

Aim for average score >4. If below 3, adjust prompts.

---

## Prompt Engineering Best Practices

### Principle 1: Be Specific

❌ Bad: "Find important changes"  
✅ Good: "Find pricing increases >5%, new features in free tier, new partnerships with known companies"

### Principle 2: Provide Examples

❌ Bad: "Pricing changes"  
✅ Good: "Pricing changes like: Pro plan $15→$18, new Enterprise tier, free trial 14→30 days"

### Principle 3: Set Thresholds

❌ Bad: "Find changes"  
✅ Good: "Find changes affecting >10% of users (e.g., free tier changes, pricing >3%)"

### Principle 4: Minimize Negatives

❌ Bad: "Don't report minor things like wording changes"  
✅ Good: "Report only customer-impacting changes: pricing, features, availability"

### Principle 5: Use Structure

❌ Bad: "Give me the analysis"  
✅ Good: "Use this exact format:\n\nCRITICAL CHANGES\n[list]\n\nNEW FEATURES\n[list]"

---

## When NOT to Change Prompts

**Don't adjust prompts if:**
- You've only run it for 1-2 weeks (need more data)
- You haven't manually verified competitor sites
- The briefing is actually accurate but you dislike the tone
- You want to add completely new functionality (add new module instead)

---

## Reverting Bad Changes

If you change a prompt and it gets worse:

1. **Undo the change** - Go back to previous prompt version
2. **Run test** - Verify it works again
3. **Take notes** - What went wrong?
4. **Try different approach** - Different wording of same idea

Keep a version history of prompts you try:
```
Claude #1 Briefing Prompt v1 - Original (good)
Claude #1 Briefing Prompt v2 - Added hiring signals (too noisy)
Claude #1 Briefing Prompt v3 - More specific thresholds (better)
```

---

## Template: Your Custom Prompt

Use this template to create your own optimized prompt:

```
You are a competitive intelligence analyst for [YOUR INDUSTRY].

MISSION: Report changes that matter to [YOUR COMPANY].

CHANGES TO ALWAYS REPORT:
- Pricing changes affecting [YOUR CUSTOMER TYPE] (thresholds: ...)
- New features in [YOUR CATEGORY] like: ...
- Partnerships with [RELEVANT COMPANIES like: ...
- [YOUR CUSTOM SIGNAL 1]
- [YOUR CUSTOM SIGNAL 2]

IGNORE: [Things not relevant to you]

FORMAT:
[YOUR PREFERRED STRUCTURE]

CONFIDENCE: Only report high-confidence changes.
```

---

## Support

**Issues with prompt output?**

1. Check the Slack briefing (is output actually wrong?)
2. Manually verify on competitor sites
3. Identify the gap (what did Claude miss/hallucinate?)
4. Adjust specific section of prompt
5. Test with manual scenario run
6. Deploy if improved

---

**Prompt tuning is an iterative process. Start with defaults, monitor quality, adjust monthly based on your specific needs.**

Next: See `deployment.md` for full setup instructions.
