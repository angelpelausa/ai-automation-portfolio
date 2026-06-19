# Competitor URL Reference
## Pricing Page URLs for Monitoring

---

## Current Monitoring URLs

These are the 4 competitors currently being scraped:

```
https://asana.com/pricing
https://monday.com/pricing
https://notion.so/pricing
https://linear.app/pricing
```

---

## Detailed Competitor Reference

### 1. Asana
- **Company:** Asana Inc.
- **Product:** Project management & collaboration
- **Current URL:** https://asana.com/pricing
- **Pricing Page:** Tiered plans (Personal, Starter, Advanced, Enterprise)
- **Key Metrics:** "Trusted by" language, emphasis on cross-functional teams
- **Last Verified:** June 2026
- **Historical URLs:**
  - https://asana.com/pricing (current)
  - https://asana.com/pricing-plans (old - deprecated)

### 2. Linear
- **Company:** Linear
- **Product:** Issue tracking & project management
- **Current URL:** https://linear.app/pricing
- **Pricing Page:** Freemium model with paid tiers
- **Key Metrics:** "33,000+ companies trusted" growth signal
- **Last Verified:** June 2026
- **Historical URLs:**
  - https://linear.app/pricing (current)
  - https://linear.app/plans (potential alternative)

### 3. monday.com
- **Company:** monday.com Ltd.
- **Product:** Work operating system / project management
- **Current URL:** https://monday.com/pricing
- **Pricing Page:** Multiple plans, free option available
- **Key Metrics:** "No credit card required" strategy
- **Last Verified:** June 2026
- **Special Features:** "People and agents included" in all tiers
- **Historical URLs:**
  - https://monday.com/pricing (current)
  - https://monday.com/plans (potential alternative)

### 4. Notion
- **Company:** Notion Labs Inc.
- **Product:** All-in-one workspace / knowledge management
- **Current URL:** https://notion.so/pricing
- **Pricing Page:** Freemium with tiered plans
- **Key Metrics:** Individual to Enterprise scaling
- **Last Verified:** June 2026
- **Special Focus:** Free tier AI features (recent launch)
- **Historical URLs:**
  - https://notion.so/pricing (current)
  - https://notion.com/pricing (alternative domain)

---

## Alternative Competitor URLs

If monitoring the main pricing pages, use these alternatives:

### Project Management Competitors
```
Clickup: https://clickup.com/pricing
Trello: https://trello.com/pricing
Wrike: https://www.wrike.com/pricing/
Basecamp: https://basecamp.com/pricing
Smartsheet: https://www.smartsheet.com/pricing
```

### No-Code Work Platform Competitors
```
Zapier: https://zapier.com/pricing
Make (formerly Integromat): https://www.make.com/pricing
Airtable: https://airtable.com/pricing
SmartSuite: https://www.smartsuite.com/pricing
```

### Team Collaboration Competitors
```
Slack: https://slack.com/pricing
Microsoft Teams: https://www.microsoft.com/microsoft-teams/compare-microsoft-teams-options
Zoom: https://zoom.us/pricing
Discord: https://discord.com/pricing
```

### CRM Competitors
```
HubSpot: https://www.hubspot.com/products/crm/crm-pricing
Salesforce: https://www.salesforce.com/editions-pricing/
Pipedrive: https://www.pipedrive.com/pricing
Close: https://close.com/pricing
```

---

## How to Update URLs

### When a Competitor Changes Their Pricing URL

**Step 1: Identify the new URL**
- Go to competitor's website
- Find their pricing page
- Copy the URL

**Step 2: Update in Apify**
1. Open Apify console
2. Open `competitor-monitor-task`
3. Click "Input"
4. Update the URL in "Start URLs"
5. Click "Save"

**Step 3: Test in Apify**
1. Click "Start" to run manually
2. Wait 2-3 minutes
3. Verify results show new pricing page content

**Step 4: Document the change**
1. Update this file with the new URL
2. Add date of change in comment
3. Keep old URL in "Historical URLs" section

### Example: Asana Pricing URL Changes

**If Asana moves pricing page:**

Before:
```
https://asana.com/pricing
```

After (hypothetical):
```
https://asana.com/plans  (new URL)
```

**Update process:**
1. Apify task: Change to `https://asana.com/plans`
2. This file: Update Asana section
3. Test: Run Apify manually to verify
4. Document: Note date of change

---

## Monitoring New Competitors

### To Add a New Competitor

**Example: Want to monitor Jira**

**Step 1: Find their pricing page**
- Search: "jira pricing"
- Go to official Jira website
- Copy pricing page URL
- Example: `https://jira.com/pricing` or `https://www.atlassian.com/software/jira/pricing`

**Step 2: Update Apify task**
1. Open `competitor-monitor-task`
2. Click "Input"
3. Add to "Start URLs":
   ```
   https://www.atlassian.com/software/jira/pricing
   ```
4. Update "Max pages per crawl" from 4 to 5
5. Click "Save"

**Step 3: Update Make.com scenario**
- Iterator will automatically handle 5 competitors
- Airtable will create 5 records instead of 3

**Step 4: Test**
- Run Apify manually
- Verify 5 results returned
- Update this documentation

### Common New Competitors to Consider

**Project Management:**
- Jira (if monitoring enterprise tools)
- Confluence (documentation)
- Smartsheet (enterprise)

**No-Code Automation:**
- Zapier (automation leader)
- Make (European alternative)
- Integromat (older Make URL)

**Work Management:**
- Clickup (rising competitor)
- Wrike (enterprise)
- Work.com (Salesforce's offering)

---

## Pricing Page Patterns

### Common Pricing Page Paths

Most companies use standard URL patterns:

```
/pricing           (most common)
/plans             (alternative)
/pricing-plans     (combined)
/products/pricing  (nested)
/enterprise        (enterprise-only)
/solutions/pricing (solution-specific)
```

If main pricing URL fails, try alternatives:
```
https://asana.com/pricing
https://asana.com/plans
https://asana.com/products/pricing
```

---

## Monitoring Non-Pricing Content

This automation monitors pricing pages. To monitor other content:

### Blog/Release Notes
```
Asana: https://blog.asana.com/
Linear: https://linear.app/updates
monday.com: https://monday.com/blog/
Notion: https://www.notion.so/releases
```

### Product/Features Pages
```
Asana: https://asana.com/product
Linear: https://linear.app
monday.com: https://monday.com/workos
Notion: https://www.notion.so
```

### Career/Hiring Pages
```
Asana: https://asana.com/jobs
Linear: https://linear.app/careers
monday.com: https://jobs.monday.com/
Notion: https://www.notion.so/careers
```

To monitor these, create separate Apify tasks and Make.com scenarios.

---

## URL Maintenance Schedule

### Weekly
- [ ] Verify all 4 URLs still accessible
- [ ] Click each URL manually to check current state

### Monthly
- [ ] Review pricing pages for URL structure changes
- [ ] Check if competitors launched new pricing pages
- [ ] Test each competitor's website speed

### Quarterly
- [ ] Evaluate if current competitor list is still relevant
- [ ] Research new market entrants
- [ ] Consider adding/removing competitors

---

## Troubleshooting Bad URLs

### "Connection refused" or "Site down"

**Verify the URL:**
1. Open URL in browser
2. Is the site responding?
3. If down, try next day
4. If permanently down, remove from list

### "404 Not Found"

**The pricing page moved:**
1. Go to competitor's main website
2. Find link to pricing
3. Copy correct URL
4. Update Apify task

### "403 Forbidden" or "Access Denied"

**Competitor blocked Apify:**
1. Use Residential proxies in Apify (costs more)
2. Or switch to Camoufox browser
3. Or manually monitor this competitor

### "Timeout" (page takes >20 seconds to load)

**Solution:**
1. Increase wait time in Apify to 20000ms
2. Or run task at different time
3. Or try residential proxy

---

## API & Programmatic Access

### If Competitors Offer APIs

Some companies offer official APIs instead of web scraping:

**Stripe Pricing API:**
```
https://api.stripe.com/v1/prices (not available without auth)
```

**GitHub Pricing API:**
```
https://api.github.com/repos (use REST API)
```

**However:** Most SaaS companies don't offer public pricing APIs, so web scraping is necessary.

---

## Regional Variations

### Different Pricing by Country

Some competitors show different pricing per region:

```
Asana US: https://asana.com/pricing
Asana EU: https://asana.eu/pricing  (if exists)
Notion US: https://notion.so/pricing
Notion JP: https://notion.so/ja (Japanese site)
```

**Current monitoring:** Only monitoring US/English pricing pages.

To add regional monitoring:
1. Create additional Apify tasks per region
2. Create separate Make.com scenario for each region
3. Store in separate Airtable tables

---

## URL Validation Checklist

Before updating any URL, verify:

- [ ] URL is accessible (not 404)
- [ ] URL contains pricing information
- [ ] URL is from official company domain
- [ ] URL loads in <20 seconds
- [ ] URL returns HTML content (not behind login)
- [ ] URL is current/active (not archived/old page)

---

## Reference

**Last Updated:** June 2026  
**Maintained by:** [Your Name]  
**Review Frequency:** Monthly

---

Next: See `claude-prompts.md` for prompt tuning guide.
