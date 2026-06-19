# Apify Setup Guide
## Web Scraper Configuration for Competitor Monitoring

---

## Overview

Apify's Web Scraper is used to automatically crawl competitor pricing pages daily and extract relevant content. This guide covers configuration and management.

---

## What Apify Does

✅ Visits 4 competitor websites daily  
✅ Renders JavaScript (pages load properly)  
✅ Extracts page content (HTML, text, titles)  
✅ Handles timeouts and retries automatically  
✅ Returns structured dataset ready for Claude analysis  

---

## Task Configuration

### Task Name
```
competitor-monitor-task
```

### Scraping Target URLs

The task is configured to scrape these URLs:

```
https://asana.com/pricing
https://monday.com/pricing
https://notion.so/pricing
https://linear.app/pricing
```

**Update these URLs if:**
- Competitor changes their pricing page URL
- You want to monitor different competitors
- You want to add/remove companies from monitoring

### Wait for Load Time
```
Value: 10000 (milliseconds = 10 seconds)
```

Why 10 seconds?
- Allows JavaScript to render
- Ensures dynamic pricing content loads
- Balances between completeness and speed

**Adjust to:**
- Increase to 15000ms if pages load slowly
- Decrease to 5000ms for faster pages (if working fine)

### Max Pages Per Crawl
```
Value: 4 (one per competitor)
```

Do not change unless adding more competitors.

---

## How to Update Competitor URLs

### Scenario 1: Competitor Changes Their Pricing URL

**Example:** Asana moves pricing from `/pricing` to `/plans`

**Steps:**
1. Go to Apify console
2. Open your `competitor-monitor-task`
3. Click "Input" (left sidebar)
4. Find the "Start URLs" section
5. Update the URL:
   ```
   Old: https://asana.com/pricing
   New: https://asana.com/plans
   ```
6. Click "Save"

### Scenario 2: Add a New Competitor

**Example:** Want to monitor Jira in addition to current 4

**Steps:**
1. Open task input
2. In "Start URLs", add new line:
   ```
   https://jira.com/pricing
   ```
3. Update "Max pages per crawl" to 5
4. Click "Save"
5. Update Make.com scenario to handle 5 competitors instead of 4

### Scenario 3: Remove a Competitor

**Example:** Stop monitoring Linear

**Steps:**
1. Open task input
2. Delete the Linear URL:
   ```
   https://linear.app/pricing
   ```
3. Update "Max pages per crawl" to 3
4. Click "Save"

---

## Testing the Scraper

### Manual Test (Recommended Weekly)

1. Go to Apify console
2. Open `competitor-monitor-task`
3. Click **"Start"** (blue button)
4. Wait 2-3 minutes
5. Click **"Results"** or **"Dataset"**
6. Verify you see:
   - ✅ HTML from each competitor
   - ✅ Competitor names visible
   - ✅ Pricing information present
   - ✅ No error messages

### Expected Results

**Successful run shows:**
```
Total requests: 4
Succeeded: 4
Failed: 0
```

**Problem run shows:**
```
Total requests: 4
Succeeded: 2 or fewer
Failed: 2 or more
```

### Common Issues During Testing

**Issue: 0 succeeded, 4 failed**

Causes:
- URLs are wrong/outdated
- Apify account out of credits
- Rate limiting (too many requests)

Solutions:
- Verify URLs are live and accessible
- Check Apify billing
- Wait 1 hour before retrying

**Issue: Some pages return empty HTML**

Causes:
- JavaScript didn't render
- Page requires authentication
- Content blocked by robots.txt

Solutions:
- Increase wait time to 15000ms
- Try switching to Camoufox browser (more stealthy)
- Contact Apify support

---

## Performance Optimization

### Execution Time

**Typical execution:**
- 2-3 minutes per task run (all 4 competitors)
- Cost: ~$0.03-0.05 per run
- Monthly cost: ~$1-1.50 (30 runs)

### Cost Management

If costs are too high:

**Option 1: Reduce frequency**
- Change schedule from daily to every 2-3 days
- Cuts costs in half
- Trade-off: Miss some daily changes

**Option 2: Reduce competitor count**
- Monitor only top 2-3 competitors
- Cuts costs 50%
- Trade-off: Less competitive intelligence

**Option 3: Use free tier optimally**
- Apify free tier: 6,500 task runs/month
- Daily monitoring: ~30 runs/month
- You're using <1% of free tier, no worries!

---

## Advanced: Browser & Proxy Settings

### Current Configuration

```
Browser: Chrome (headless)
Rendering: JavaScript enabled
Proxies: Datacenter (default)
User-Agent: Standard Mozilla string
```

### When to Change Proxies

**If sites start blocking Apify:**

1. Open task settings
2. Find "Proxy configuration"
3. Change from "Datacenter" to "Residential"
4. This rotates through real home IP addresses
5. Harder to detect as scraper

**Cost impact:** Residential proxies cost more. Use only if needed.

### When to Change Browser

**If sites block headless Chrome:**

1. Change browser from "Chrome" to "Camoufox"
2. Camoufox is more stealthy (mimics real Firefox)
3. Better for anti-scraping detection

**Trade-off:** Slightly slower but more reliable.

---

## Troubleshooting

### Task shows "Request queue error"

**Solution:**
- Wait 5 minutes
- Click "Start" again
- Usually temporary Apify issue

### Task timeout (runs >5 minutes)

**Solution:**
- Reduce max pages or wait time
- Or try at different time of day

### Inconsistent results (some days work, some don't)

**Solution:**
- Competitor sites might be overloaded
- Try running at different time (not 8 AM)
- Add retry logic in Make.com

---

## Monitoring

### Daily Checks

- [ ] Task ran successfully in Make.com execution history
- [ ] Dataset returned 4 results (one per competitor)
- [ ] No failed requests reported

### Weekly Checks

- [ ] Manual test run in Apify console
- [ ] Verify all URLs still accessible
- [ ] Check for any competitor site changes

### Monthly Checks

- [ ] Review Apify usage stats
- [ ] Check for pricing URL changes
- [ ] Confirm 4 competitors still relevant

---

## Best Practices

1. **Always test manually before major changes**
   - Don't change URLs without testing first
   - Run manual test to verify new URLs work

2. **Keep competitor list current**
   - Remove defunct competitors
   - Add new market entrants
   - Review quarterly

3. **Monitor wait times**
   - If pages get slower, increase wait time
   - If consistently fast, decrease to save time

4. **Respect robots.txt**
   - Apify does this automatically
   - But verify no compliance issues

5. **Log changes**
   - When you add/remove competitors, update documentation
   - Keep track of URL changes over time

---

## Reference

### Apify Console Links

- Task runs: https://console.apify.com/view/runs
- Task details: https://console.apify.com/actors/tasks
- API documentation: https://docs.apify.com/api/actor

### Alternative Scrapers (If Needed)

- **Bright Data** - Enterprise scraping (expensive, most reliable)
- **Scrapy** - Open source Python framework (DIY, requires coding)
- **Selenium** - Browser automation (slower, for complex sites)

---

## Conclusion

Apify Web Scraper handles 99% of competitor monitoring needs reliably. For most companies, the current setup requires minimal maintenance beyond keeping URLs updated.

Next: See `competitor-urls.md` for comprehensive URL reference.
