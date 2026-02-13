#!/usr/bin/env python3
"""
Daily Research Article Curator
Fetches articles from RSS feeds, lets you select the best ones,
and automatically updates your research archive HTML.

Requirements:
    pip install feedparser requests beautifulsoup4 python-dateutil

Usage:
    python update_research.py
"""

import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from dateutil import parser as date_parser
import re
import json
import os

# RSS Feeds - High quality sources for AI + Design + Creativity research
RSS_FEEDS = [
    # Google News RSS - reliable, current, keyword-targeted
    "https://news.google.com/rss/search?q=artificial+intelligence+creativity+research&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=AI+design+tools+2026&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=AI+augmented+design&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=generative+AI+creative+workflow&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=human+creativity+artificial+intelligence&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=UX+design+AI+research&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=AI+design+education&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=design+thinking+artificial+intelligence&hl=en-US&gl=US&ceid=US:en",
]

# Keywords to filter for relevance
KEYWORDS = [
    'ai', 'artificial intelligence', 'machine learning', 'generative',
    'creativity', 'creative', 'design', 'designer', 'ux', 'ui',
    'human-computer', 'hci', 'interaction', 'augment', 'tool',
    'workflow', 'practice', 'artist', 'maker'
]

def fetch_articles(days_back=3):
    """Fetch articles from all RSS feeds from the last N days."""
    print("📡 Fetching articles from RSS feeds...")
    print("   (This may take 30-60 seconds...)\n")
    
    cutoff_date = datetime.now() - timedelta(days=days_back)
    all_articles = []
    
    for i, feed_url in enumerate(RSS_FEEDS, 1):
        print(f"   [{i}/{len(RSS_FEEDS)}] Checking {feed_url[:50]}...", end=" ", flush=True)
        try:
            # Set timeout to avoid hanging
            feed = feedparser.parse(feed_url)
            
            if not feed.entries:
                print("❌ No entries")
                continue
                
            source_name = feed.feed.get('title', 'Unknown Source')
            found_count = 0
            
            for entry in feed.entries:
                # Parse publication date
                pub_date = None
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    pub_date = datetime(*entry.published_parsed[:6])
                elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                    pub_date = datetime(*entry.updated_parsed[:6])
                
                # Skip if too old
                if pub_date and pub_date < cutoff_date:
                    continue
                
                # Extract text for keyword matching
                text_to_search = f"{entry.get('title', '')} {entry.get('summary', '')}".lower()
                
                # Check if any keyword matches
                if any(keyword in text_to_search for keyword in KEYWORDS):
                    all_articles.append({
                        'title': entry.get('title', 'No Title'),
                        'url': entry.get('link', ''),
                        'source': source_name,
                        'date': pub_date,
                        'summary': entry.get('summary', '')[:300]  # First 300 chars
                    })
                    found_count += 1
            
            print(f"✅ Found {found_count}")
        
        except Exception as e:
            print(f"❌ Error: {str(e)[:30]}")
    
    print()
    
    # Sort by date (newest first)
    all_articles.sort(key=lambda x: x['date'] if x['date'] else datetime.min, reverse=True)
    
    # Remove duplicates by URL
    seen_urls = set()
    unique_articles = []
    for article in all_articles:
        if article['url'] not in seen_urls:
            seen_urls.add(article['url'])
            unique_articles.append(article)
    
    return unique_articles[:30]  # Return top 30 most recent

def extract_metadata(url):
    """Extract additional metadata from article page (optional enhancement)."""
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Try to find author
        author = None
        author_meta = soup.find('meta', {'name': 'author'})
        if author_meta:
            author = author_meta.get('content')
        
        # Try to find institution/organization
        org = None
        org_meta = soup.find('meta', {'property': 'article:publisher'})
        if org_meta:
            org = org_meta.get('content')
        
        return {'author': author, 'institution': org}
    except:
        return {'author': None, 'institution': None}

def categorize_article(title, summary):
    """Auto-categorize article based on content."""
    text = f"{title} {summary}".lower()
    
    if any(word in text for word in ['study', 'research', 'university', 'findings', 'paper']):
        return 'Research'
    elif any(word in text for word in ['tool', 'software', 'platform', 'app', 'figma', 'adobe']):
        return 'Tools'
    elif any(word in text for word in ['industry', 'market', 'adoption', 'survey', 'report']):
        return 'Industry'
    elif any(word in text for word in ['practice', 'workflow', 'process', 'method', 'technique']):
        return 'Practice'
    elif any(word in text for word in ['education', 'learning', 'teaching', 'course', 'student']):
        return 'Education'
    else:
        return 'Trends'

PREMIUM_SOURCES = [
    'arxiv', 'harvard business review', 'hbr', 'nature', 'mit technology review',
    'the verge', 'wired', 'science', 'sciencedaily', 'psypost', 'acm',
    'stanford', 'carnegie mellon', 'cmu', 'mit media lab', 'nngroup',
    'nielsen norman', 'fast company', 'macarthur', 'aaai', 'chi conference',
    'new york times', 'the atlantic', 'financial times', 'economist'
]

def display_candidates(articles):
    """Display articles for user selection, flagging premium sources."""

    # Separate premium from standard
    premium = []
    for i, article in enumerate(articles, 1):
        source_lower = article['source'].lower()
        title_lower = article['title'].lower()
        if any(p in source_lower or p in title_lower for p in PREMIUM_SOURCES):
            premium.append((i, article))

    # Show premium sources first
    if premium:
        print("=" * 80)
        print("⭐  HIGH-VALUE SOURCES — CHECK THESE FIRST")
        print("    These are from premium sources. Find them yourself if the link")
        print("    doesn't resolve directly.")
        print("=" * 80)
        print()
        for i, article in premium:
            date_str = article['date'].strftime('%b %d, %Y') if article['date'] else 'Unknown Date'
            print(f"  [{i}] {article['title']}")
            print(f"      Source: {article['source']} | {date_str}")
            print(f"      🔗 {article['url']}")
            print()
        print("=" * 80)
        print()

    # Show all candidates
    print("=" * 80)
    print("📰 ALL ARTICLE CANDIDATES")
    print("=" * 80)
    print()
    
    for i, article in enumerate(articles, 1):
        date_str = article['date'].strftime('%b %d, %Y') if article['date'] else 'Unknown Date'
        source_lower = article['source'].lower()
        title_lower = article['title'].lower()
        is_premium = any(p in source_lower or p in title_lower for p in PREMIUM_SOURCES)
        star = "⭐ " if is_premium else "   "
        print(f"{star}[{i}] {article['title']}")
        print(f"       Source: {article['source']} | {date_str}")
        print(f"       🔗 {article['url']}")
        print()
    
    print("=" * 80)
    print()

def get_user_selection(max_num):
    """Get user's article selections."""
    while True:
        print(f"📌 Select 8-12 articles (e.g., '1,4,7,9,12,15,18,20'):")
        selection = input("> ").strip()
        
        try:
            selected = [int(x.strip()) for x in selection.split(',')]
            
            # Validate
            if not all(1 <= num <= max_num for num in selected):
                print(f"❌ All numbers must be between 1 and {max_num}")
                continue
            
            if len(selected) < 8 or len(selected) > 12:
                print(f"❌ Please select 8-12 articles (you selected {len(selected)})")
                continue
            
            return selected
        
        except ValueError:
            print("❌ Invalid format. Use comma-separated numbers (e.g., '1,3,5,7')")

def format_article_for_html(article, article_id):
    """Format article data as JavaScript object for HTML insertion."""
    
    # Clean and escape strings
    def clean(text):
        if not text:
            return ""
        # Remove HTML tags
        text = re.sub('<[^<]+?>', '', str(text))
        # Escape quotes
        text = text.replace("'", "\\'").replace('"', '\\"')
        # Limit length
        return text[:500]
    
    category = categorize_article(article['title'], article['summary'])
    
    date_str = article['date'].strftime('%b %d, %Y') if article['date'] else 'Recently'
    date_sort = article['date'].strftime('%Y-%m-%d') if article['date'] else '2026-01-01'
    
    # Extract reading time estimate (rough: 200 words per minute)
    word_count = len(article['summary'].split())
    read_time = max(1, word_count // 40)  # Conservative estimate
    
    return f"""                {{
                    id: {article_id},
                    headline: "{clean(article['title'])}",
                    source: "{clean(article['source'])}",
                    date: "{date_str}",
                    dateSort: "{date_sort}",
                    readTime: "{read_time} min",
                    category: "{category}",
                    topics: ["AI", "Design"],
                    experts: [],
                    institution: "",
                    summary: "{clean(article['summary'])}",
                    url: "{article['url']}",
                    keyInsight: ""
                }}"""

def update_html_file(selected_articles, html_path='research-archive.html'):
    """Update the HTML file with new articles."""
    
    if not os.path.exists(html_path):
        print(f"❌ HTML file not found: {html_path}")
        return False
    
    # Read current HTML
    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Find the articles array in the JavaScript
    articles_pattern = r'const articles = \[(.*?)\];'
    match = re.search(articles_pattern, html_content, re.DOTALL)
    
    if not match:
        print("❌ Could not find articles array in HTML file")
        return False
    
    # Get current article ID (find highest ID)
    current_ids = re.findall(r'id: (\d+)', match.group(1))
    next_id = max([int(id) for id in current_ids]) + 1 if current_ids else 1
    
    # Format new articles
    new_articles_js = []
    for article in selected_articles:
        new_articles_js.append(format_article_for_html(article, next_id))
        next_id += 1
    
    # Combine with existing articles
    existing_articles = match.group(1).strip()
    if existing_articles.endswith(','):
        existing_articles = existing_articles[:-1]
    
    combined_articles = existing_articles + ',\n' + ',\n'.join(new_articles_js)
    
    # Replace in HTML
    new_html = re.sub(
        articles_pattern,
        f'const articles = [{combined_articles}\n            ];',
        html_content,
        flags=re.DOTALL
    )
    
    # Write back
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(new_html)
    
    return True

def main():
    """Main workflow."""
    print()
    print("🔬 AI-AUGMENTED DESIGN RESEARCH CURATOR")
    print("=" * 80)
    print()
    
    # Fetch articles
    articles = fetch_articles(days_back=2)
    
    if not articles:
        print("❌ No articles found matching criteria")
        return
    
    print(f"✅ Found {len(articles)} relevant articles")
    print()
    
    # Display candidates
    display_candidates(articles)
    
    # Get user selection
    selections = get_user_selection(len(articles))
    
    # Get selected articles
    selected_articles = [articles[i-1] for i in selections]
    
    print()
    print(f"✅ You selected {len(selected_articles)} articles")
    print()
    
    # Confirm
    print("Selected articles:")
    for i, article in enumerate(selected_articles, 1):
        print(f"  {i}. {article['title'][:60]}...")
    print()
    
    confirm = input("❓ Add these to your research archive? (y/n): ").strip().lower()
    
    if confirm != 'y':
        print("❌ Cancelled")
        return
    
    # Update HTML
    print()
    print("📝 Updating HTML file...")
    
    if update_html_file(selected_articles):
        print("✅ Success! Your research archive has been updated.")
        print(f"   Added {len(selected_articles)} new articles")
    else:
        print("❌ Failed to update HTML file")

if __name__ == "__main__":
    main()
