import asyncio
import gc
import os
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from telegram import Bot
from dotenv import load_dotenv

load_dotenv()

from config import (
    TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL_ID,
    FETCH_INTERVAL_MINUTES, MAX_ARTICLES_PER_CYCLE,
    SLEEP_BETWEEN_ARTICLES,
)
from fetcher.rss_reader import fetch_all_feeds
from fetcher.newsapi_client import fetch_newsapi_articles
from processor.translator import translate_article
from processor.image_finder import resolve_image
from processor.deduplicator import is_duplicate
from publisher.telegram_bot import publish_article
from database.db_handler import init_db, mark_published, cleanup_old_records

bot = Bot(token=TELEGRAM_BOT_TOKEN)


async def news_cycle():
    print("\n🔄 بدء دورة جلب الأخبار...")

    # 1. جلب الأخبار من RSS + NewsAPI
    rss_articles    = await fetch_all_feeds()
    news_articles   = await fetch_newsapi_articles(page_size=10)
    all_articles    = rss_articles + news_articles

    # 2. تصفية المكررات
    new_articles = [
        a for a in all_articles
        if a["title"] and not is_duplicate(a["url"], a["title"])
    ]
    print(f"✅ {len(new_articles)} خبر جديد من أصل {len(all_articles)}")

    # 3. معالجة ونشر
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
                "title_ar":   translated["title_ar"],
                "summary_ar": translated["summary_ar"],
                "hashtags":   translated["hashtags"],
                "image_url":  image_url,
            }

            await publish_article(bot, TELEGRAM_CHANNEL_ID, article_data)
            mark_published(article["url"], article["title"], article["source"])
            published_count += 1

            await asyncio.sleep(SLEEP_BETWEEN_ARTICLES)

        except Exception as e:
            print(f"❌ خطأ في معالجة الخبر [{article.get('title','')[:40]}]: {e}")
            continue

    print(f"📨 تم نشر {published_count} خبر")
    gc.collect()


async def main():
    init_db()
    print("🤖 البوت يعمل — Tech News Bot")

    scheduler = AsyncIOScheduler(timezone="Asia/Baghdad")
    scheduler.add_job(news_cycle,          "interval", minutes=FETCH_INTERVAL_MINUTES)
    scheduler.add_job(cleanup_old_records, "interval", hours=24)
    scheduler.start()

    # دورة فورية عند الإطلاق
    await news_cycle()

    while True:
        await asyncio.sleep(3600)


if __name__ == "__main__":
    asyncio.run(main())
