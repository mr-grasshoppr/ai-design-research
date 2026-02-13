# Daily Research Curator - Setup Guide

## One-Time Setup (5 minutes)

### 1. Install Python Dependencies

Open your terminal and run:

```bash
pip install feedparser requests beautifulsoup4 python-dateutil
```

### 2. Put Files Together

Make sure these files are in the same folder:
- `update_research.py` (the script)
- `research-archive.html` (your website)

### 3. Test It

```bash
python update_research.py
```

---

## Daily Usage (5-10 minutes)

Every morning:

```bash
python update_research.py
```

**What happens:**
1. Script fetches ~30 new articles from RSS feeds
2. Shows you the candidates with [1], [2], [3], etc.
3. You type the numbers of articles you want (e.g., `1,4,7,9,12,15,18,20`)
4. Confirms your selection
5. Automatically updates `research-archive.html`
6. You're done! Refresh your browser to see new articles

---

## Customizing RSS Feeds

Edit `update_research.py` and modify the `RSS_FEEDS` list:

```python
RSS_FEEDS = [
    "http://export.arxiv.org/rss/cs.AI",
    "https://www.technologyreview.com/feed/",
    # Add your own feeds here
    "https://example.com/feed.xml",
]
```

**Good sources to add:**
- Your favorite design blogs
- University research lab news feeds
- Industry publication RSS feeds
- Conference announcement feeds

---

## Customizing Keywords

Edit the `KEYWORDS` list to filter what shows up:

```python
KEYWORDS = [
    'ai', 'creativity', 'design', 'ux',
    # Add specific topics you care about
    'generative design', 'design systems', 'research',
]
```

---

## Troubleshooting

**"No articles found":**
- Try increasing `days_back=2` to `days_back=7` on line 78
- Check if RSS feeds are working (some require authentication)

**"Could not find articles array":**
- Make sure `research-archive.html` is in the same folder
- Don't manually edit the JavaScript articles array structure

**Script runs but nothing appears on site:**
- Hard refresh your browser (Cmd+Shift+R or Ctrl+Shift+R)
- Check browser console for JavaScript errors

---

## Advanced: Running Automatically

Want this to run at 6am every day without you?

**Mac/Linux:**
```bash
# Edit crontab
crontab -e

# Add this line (runs at 6am daily):
0 6 * * * cd /path/to/your/folder && python update_research.py --auto
```

**Windows:**
Use Task Scheduler to run the script daily.

Note: You'd need to modify the script to auto-select articles (e.g., take top 10 by date).

---

## Tips

- **Bookmark your feeds** - Run through candidates while drinking coffee
- **Skip weekends** - Only run Mon-Fri if you want
- **Adjust quantity** - Script enforces 8-12 articles, edit line 143 to change
- **Export regularly** - Hit "Export CSV" to back up your research database

---

## Support

If something breaks:
1. Check you have the latest Python 3
2. Reinstall dependencies: `pip install --upgrade feedparser requests beautifulsoup4 python-dateutil`
3. Make sure HTML file hasn't been manually corrupted

Enjoy your daily research curation! ☕📚
