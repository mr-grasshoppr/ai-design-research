#!/usr/bin/env python3
"""
SIMPLIFIED Research Curator - Test Version
Uses Google News RSS which is more reliable.
"""

import feedparser
from datetime import datetime
import re

print("\n🔬 SIMPLIFIED RESEARCH CURATOR (TEST VERSION)")
print("=" * 80)
print()

# Use Google News RSS - much more reliable
FEEDS = [
    "https://news.google.com/rss/search?q=artificial+intelligence+design&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=AI+creativity&hl=en-US&gl=US&ceid=US:en",
]

print("📡 Fetching articles from Google News RSS...")
print()

all_articles = []

for feed_url in FEEDS:
    print(f"   Checking: {feed_url[:60]}...")
    try:
        feed = feedparser.parse(feed_url)
        print(f"   ✅ Found {len(feed.entries)} entries\n")
        
        for entry in feed.entries[:10]:  # Take first 10 from each
            all_articles.append({
                'title': entry.get('title', 'No Title'),
                'url': entry.get('link', ''),
                'source': entry.get('source', {}).get('title', 'Google News'),
                'date': datetime.now().strftime('%b %d, %Y'),
            })
    except Exception as e:
        print(f"   ❌ Error: {e}\n")

print("=" * 80)
print(f"\n✅ FOUND {len(all_articles)} ARTICLES\n")
print("=" * 80)
print()

# Display first 10
for i, article in enumerate(all_articles[:20], 1):
    print(f"[{i}] {article['title']}")
    print(f"    Source: {article['source']}")
    print(f"    URL: {article['url']}")
    print()

print("=" * 80)
print()
print("✅ If you can see articles above, the basic system works!")
print("   The full version will have better sources and auto-update your HTML.")
print()
