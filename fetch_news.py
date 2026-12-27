import html
import re
import socket
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import feedparser

# Don't let one slow website freeze the whole app (10-second max wait)
socket.setdefaulttimeout(10)

BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    )
}

# 28 live RSS feeds across major topics
FEEDS = {
    # World, India & Politics
    "World": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "India": "https://www.thehindu.com/news/national/feeder/default.rss",
    "Tamil Nadu": "https://www.thehindu.com/news/national/tamil-nadu/feeder/default.rss",
    "Politics": "https://feeds.bbci.co.uk/news/politics/rss.xml",
    "Trending in India": "https://indianexpress.com/section/trending/trending-in-india/feed/",

    # AI, Tech & Science
    "AI": "https://techcrunch.com/category/artificial-intelligence/feed/",
    "AI Research": "https://news.mit.edu/rss/topic/artificial-intelligence2",
    "Technology": "https://www.theverge.com/rss/index.xml",
    "Gadgets": "https://indianexpress.com/section/technology/gadgets/feed/",
    "Science": "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml",
    "Space": "https://www.nasa.gov/news-release/feed/",
    "Future & Innovation": "https://www.bbc.com/future/feed.rss",

    # Business & Finance
    "Business": "https://feeds.bbci.co.uk/news/business/rss.xml",
    "Markets": "https://www.thehindu.com/business/markets/feeder/default.rss",
    "Economy": "https://feeds.bbci.co.uk/news/business/economy/rss.xml",
    "Startups": "https://techcrunch.com/feed/",

    # Sports
    "Cricket": "https://www.thehindu.com/sport/cricket/feeder/default.rss",
    "Football": "https://feeds.bbci.co.uk/sport/football/rss.xml",
    "Formula 1": "https://feeds.bbci.co.uk/sport/formula1/rss.xml",
    "Tennis": "https://feeds.bbci.co.uk/sport/tennis/rss.xml",

    # Gaming, Movies, Music & Lifestyle
    "Gaming": "https://feeds.ign.com/ign/all",
    "Entertainment": "https://indianexpress.com/section/entertainment/feed/",
    "Music": "https://indianexpress.com/section/entertainment/music/feed/",
    "Culture & Arts": "https://www.bbc.com/culture/feed.rss",
    "Travel": "https://www.bbc.com/travel/feed.rss",
    "Auto & Travel": "https://indianexpress.com/section/auto-travel/feed/",
    "Health": "https://feeds.bbci.co.uk/news/health/rss.xml",
    "Education": "https://feeds.bbci.co.uk/news/education/rss.xml",
}


def clean_html(text: str) -> str:
    """Removes messy HTML tags like <p> or <a> so summaries are plain readable text."""
    return re.sub(r"<[^>]+>", "", text).strip()


def fetch_og_image(url: str) -> str:
    """Peeks at the top of an article webpage to grab its og:image / twitter:image thumbnail."""
    if not url:
        return ""
    try:
        req = urllib.request.Request(url, headers=BROWSER_HEADERS)
        with urllib.request.urlopen(req, timeout=6) as resp:
            # Read only the first 40 KB (meta tags always live at the top in <head>)
            chunk = resp.read(40960).decode("utf-8", errors="ignore")

        patterns = [
            r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
            r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)["\']',
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']twitter:image["\']',
        ]
        for pattern in patterns:
            match = re.search(pattern, chunk, flags=re.IGNORECASE)
            if match:
                img_url = html.unescape(match.group(1).strip())
                if img_url.startswith("http"):
                    return img_url
    except Exception:
        pass
    return ""


def extract_image(entry) -> str:
    """Checks the common RSS spots first; if empty, checks the article webpage."""
    if "media_thumbnail" in entry and entry.media_thumbnail:
        return entry.media_thumbnail[0].get("url", "")

    if "media_content" in entry and entry.media_content:
        return entry.media_content[0].get("url", "")

    if "enclosures" in entry and entry.enclosures:
        enc = entry.enclosures[0]
        if "image" in enc.get("type", ""):
            return enc.get("href", "")

    summary = entry.get("summary", "")
    match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', summary)
    if match:
        return match.group(1)

    if "content" in entry and entry.content:
        content_html = entry.content[0].get("value", "")
        match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', content_html)
        if match:
            return match.group(1)

    return ""


def fetch_single_topic(topic: str, url: str, limit: int) -> list[dict]:
    """Fetches articles for ONE topic safely (if a site fails, it won't crash the app)."""
    results = []
    try:
        feed = feedparser.parse(url)
        for entry in feed.entries[:limit]:
            results.append({
                "topic": topic,
                "title": entry.get("title", "Untitled").strip(),
                "link": entry.get("link", ""),
                "image": extract_image(entry),
                "summary": clean_html(entry.get("summary", ""))[:300],
            })
    except Exception as e:
        print(f"  [Skipped {topic}: {e}]")
    return results


def fetch_articles(selected_topics: list[str] | None = None, limit_per_topic: int = 4) -> list[dict]:
    """Fetches multiple topics in parallel, then fills in missing thumbnails from og:image."""
    topics_to_fetch = (
        {t: FEEDS[t] for t in selected_topics if t in FEEDS}
        if selected_topics
        else FEEDS
    )

    articles = []
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [
            executor.submit(fetch_single_topic, topic, url, limit_per_topic)
            for topic, url in topics_to_fetch.items()
        ]
        for future in as_completed(futures):
            articles.extend(future.result())

    # Fill missing thumbnails in parallel so it stays fast
    missing = [a for a in articles if not a["image"]]
    if missing:
        with ThreadPoolExecutor(max_workers=8) as executor:
            future_map = {executor.submit(fetch_og_image, a["link"]): a for a in missing}
            for future in as_completed(future_map):
                article = future_map[future]
                found = future.result()
                if found:
                    article["image"] = found

    return articles


if __name__ == "__main__":
    items = fetch_articles(selected_topics=["AI", "Cricket"], limit_per_topic=4)
    with_images = sum(1 for item in items if item["image"])
    print(f"\nFetched {len(items)} articles | With images: {with_images}/{len(items)}\n")
    for item in items:
        img_status = "YES" if item["image"] else "NO"
        print(f"[{item['topic']}] (img: {img_status}) {item['title']}")
