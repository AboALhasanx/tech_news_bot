import asyncio
from telegram import Bot
from publisher.tts_engine import text_to_speech, cleanup_audio
from config import SLEEP_BETWEEN_MESSAGES


def format_post(title_ar: str, summary_ar: str,
                source_name: str, url: str, hashtags: str) -> str:
    return (
        f"📌 *{title_ar}*\n\n"
        f"{summary_ar}\n\n"
        f"🔗 [المصدر: {source_name}]({url})\n\n"
        f"{hashtags}"
    )


async def publish_article(bot: Bot, channel_id: str, article_data: dict):
    caption = format_post(
        article_data["title_ar"],
        article_data["summary_ar"],
        article_data["source"],
        article_data["url"],
        article_data["hashtags"],
    )

    # 1. إرسال الصورة + النص
    image_url = article_data.get("image_url")
    if image_url:
        try:
            await bot.send_photo(
                chat_id=channel_id,
                photo=image_url,
                caption=caption,
                parse_mode="Markdown",
            )
        except Exception:
            await bot.send_message(
                chat_id=channel_id,
                text=caption,
                parse_mode="Markdown",
                disable_web_page_preview=False,
            )
    else:
        await bot.send_message(
            chat_id=channel_id,
            text=caption,
            parse_mode="Markdown",
        )

    await asyncio.sleep(SLEEP_BETWEEN_MESSAGES)

    # 2. إرسال الصوت
    tts_text = f"{article_data['title_ar']}. {article_data['summary_ar']}"
    audio_path = await text_to_speech(tts_text)
    if audio_path:
        try:
            with open(audio_path, "rb") as af:
                await bot.send_voice(
                    chat_id=channel_id,
                    voice=af,
                    caption="🎧 استمع للخبر",
                )
        except Exception as e:
            print(f"[Telegram] خطأ في إرسال الصوت: {e}")
        finally:
            await cleanup_audio(audio_path)
    else:
        await bot.send_message(
            chat_id=channel_id,
            text="🎧 الصوت غير متاح لهذا الخبر",
        )
