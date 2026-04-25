import asyncio
import gc

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from dotenv import load_dotenv
from telegram import Bot
from telegram.request import HTTPXRequest

load_dotenv()

from config import (
    FETCH_INTERVAL_MINUTES,
    MAX_ARTICLES_PER_CYCLE,
    SLEEP_BETWEEN_ARTICLES,
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHANNEL_ID,
)
from database.db_handler import cleanup_old_records, init_db, mark_published
from fetcher.newsapi_client import fetch_newsapi_articles
from fetcher.rss_reader import fetch_all_feeds
from processor.deduplicator import is_duplicate
from processor.image_finder import resolve_image
from processor.translator import translate_article
from publisher.telegram_bot import publish_article

bot_request = HTTPXRequest(
    connection_pool_size=8,
    connect_timeout=30.0,
    read_timeout=30.0,
    write_timeout=30.0,
    pool_timeout=30.0,
)
bot = Bot(token=TELEGRAM_BOT_TOKEN, request=bot_request)


async def news_cycle():
    print("\n[Cycle] Starting news fetch cycle...")

    rss_articles = await fetch_all_feeds()
    news_articles = await fetch_newsapi_articles(page_size=10)
    all_articles = rss_articles + news_articles

    new_articles = [
        article
        for article in all_articles
        if article.get("title")
        and article.get("url")
        and not is_duplicate(article["url"], article["title"])
    ]
    print(f"[Cycle] {len(new_articles)} fresh articles out of {len(all_articles)} fetched")

    published_count = 0
    for article in new_articles[:MAX_ARTICLES_PER_CYCLE]:
        try:
            translated = await translate_article(article["title"], article["summary"])
            if not translated:
                continue

            image_url = await resolve_image(
                article.get("image"),
                article["url"],
                translated.get("image_keyword", "technology"),
            )

            article_data = {
                **article,
                "title_ar": translated["title_ar"],
                "summary_ar": translated["summary_ar"],
                "hashtags": translated["hashtags"],
                "image_url": image_url,
            }

            await publish_article(bot, TELEGRAM_CHANNEL_ID, article_data)
            mark_published(article["url"], article["title"], article["source"])
            published_count += 1

            await asyncio.sleep(SLEEP_BETWEEN_ARTICLES)
        except Exception as exc:
            print(f"[Cycle] Failed to process article [{article.get('title', '')[:40]}]: {exc}")

    print(f"[Cycle] Published {published_count} articles")
    gc.collect()


async def main():
    init_db()
    print("[Bot] Tech News Bot is running")

    scheduler = AsyncIOScheduler(timezone="Asia/Baghdad")
    scheduler.add_job(news_cycle, "interval", minutes=FETCH_INTERVAL_MINUTES)
    scheduler.add_job(cleanup_old_records, "interval", hours=24)
    scheduler.start()

    await news_cycle()

    while True:
        await asyncio.sleep(3600)


if __name__ == "__main__":
    asyncio.run(main())
