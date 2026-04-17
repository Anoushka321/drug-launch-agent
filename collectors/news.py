import feedparser
import hashlib
from datetime import datetime
from db import get_conn

FEEDS = [
    "https://www.fiercepharma.com/rss/xml",
    "https://www.biopharmadive.com/feeds/news/",
    "https://www.drugdiscoverytrends.com/feed/",
    "https://feeds.feedburner.com/FierceBiotech",
]

def fetch_rss_feeds():
    conn = get_conn()
    saved = 0
    for url in FEEDS:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:20]:
                uid = hashlib.md5(entry.get("link", "").encode()).hexdigest()
                summary = entry.get("summary", "")[:500]
                conn.execute("""
                    INSERT OR IGNORE INTO news_items
                    (id, title, source, url, summary, published, fetched_at)
                    VALUES (?,?,?,?,?,?,?)
                """, (
                    uid,
                    entry.get("title", ""),
                    feed.feed.get("title", ""),
                    entry.get("link", ""),
                    summary,
                    entry.get("published", ""),
                    datetime.now().isoformat()
                ))
                saved += 1
        except Exception as e:
            print(f"Error parsing feed {url}: {e}")
            continue

    conn.commit()
    conn.close()
    print(f"News: saved {saved} items")
