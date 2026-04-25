import asyncio
from datetime import datetime, timedelta, timezone

import feedparser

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
            if not pub_date:
                continue

            pub_dt = datetime(*pub_date[:6], tzinfo=timezone.utc)
            if pub_dt < cutoff:
                continue

            articles.append(
                {
                    "title": entry.get("title", "").strip(),
                    "url": entry.get("link", ""),
                    "summary": entry.get("summary", ""),
                    "image": extract_image(entry),
                    "published": pub_date,
                    "source": feed.feed.get("title", url),
                    "category": "general",
                }
            )
        return articles
    except Exception as exc:
        print(f"[RSS] Failed to parse {url}: {exc}")
        return []


async def fetch_all_feeds() -> list[dict]:
    loop = asyncio.get_event_loop()
    tasks = []
    for urls in RSS_SOURCES.values():
        for url in urls:
            tasks.append(loop.run_in_executor(None, parse_feed, url))

    results = await asyncio.gather(*tasks, return_exceptions=True)
    all_articles = []
    for result in results:
        if isinstance(result, list):
            all_articles.extend(result)

    all_articles.sort(
        key=lambda article: article["published"] if article["published"] else (0,) * 9,
        reverse=True,
    )
    return all_articles
