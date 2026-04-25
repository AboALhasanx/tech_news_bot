import feedparser
import httpx
import asyncio
from datetime import datetime, timedelta, timezone
from fetcher.sources import RSS_SOURCES


def extract_image(entry) -> str | None:
    if hasattr(entry, "media_content"):
        for media in entry.media_content:
            if media.get("type", "").startswith("image"):
                return media.get("url")
    if entry.get("enclosures"):
        for enc in entry.enclosures:
            if "image" in enc.get("type", ""):
                return enc.get("href")
    return None


def parse_feed(url: str) -> list[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=8)
    try:
        feed = feedparser.parse(url)
        articles = []
        for entry in feed.entries:
            pub_date = entry.get("published_parsed")
            if pub_date:
                pub_dt = datetime(*pub_date[:6], tzinfo=timezone.utc)
                if pub_dt < cutoff:
                    continue
            elif not pub_date:
                # تجاهل الخبر إن لم يحمل تاريخاً
                continue
            articles.append({
                "title":     entry.get("title", "").strip(),
                "url":       entry.get("link", ""),
                "summary":   entry.get("summary", ""),
                "image":     extract_image(entry),
                "published": pub_date,
                "source":    feed.feed.get("title", url),
                "category":  "general",
            })
        return articles
    except Exception as e:
        print(f"[RSS] خطأ في {url}: {e}")
        return []


async def fetch_all_feeds() -> list[dict]:
    loop = asyncio.get_event_loop()
    tasks = []
    for category, urls in RSS_SOURCES.items():
        for url in urls:
            tasks.append(loop.run_in_executor(None, parse_feed, url))

    results = await asyncio.gather(*tasks, return_exceptions=True)
    all_articles = []
    for res in results:
        if isinstance(res, list):
            all_articles.extend(res)

    # ترتيب من الأحدث للأقدم
    all_articles.sort(
        key=lambda a: a["published"] if a["published"] else (0,) * 9,
        reverse=True,
    )
    return all_articles
