import asyncio
from html import escape

from telegram import Bot
from telegram.error import TimedOut

from config import SLEEP_BETWEEN_MESSAGES
from publisher.tts_engine import cleanup_audio, text_to_speech


def format_post(title_ar: str, summary_ar: str, source_name: str, url: str, hashtags: str) -> str:
    safe_title = escape(title_ar or "")
    safe_summary = escape(summary_ar or "")
    safe_source = escape(source_name or "Source")
    safe_url = escape(url or "", quote=True)

    return (
        f"📌 <b>{safe_title}</b>\n\n"
        f"{safe_summary}\n\n"
        f'🔗 <a href="{safe_url}">المصدر: {safe_source}</a>\n\n'
        f"{hashtags}"
    )


async def _with_retry(action, label: str, retries: int = 3):
    last_exc = None
    for attempt in range(1, retries + 1):
        try:
            return await action()
        except TimedOut as exc:
            last_exc = exc
            print(f"[Telegram] {label} timed out on attempt {attempt}/{retries}")
            if attempt < retries:
                await asyncio.sleep(attempt * 2)
        except Exception:
            raise
    raise last_exc


async def publish_article(bot: Bot, channel_id: str, article_data: dict):
    caption = format_post(
        article_data["title_ar"],
        article_data["summary_ar"],
        article_data["source"],
        article_data["url"],
        article_data["hashtags"],
    )

    image_url = article_data.get("image_url")
    if image_url:
        try:
            await _with_retry(
                lambda: bot.send_photo(
                    chat_id=channel_id,
                    photo=image_url,
                    caption=caption,
                    parse_mode="HTML",
                ),
                "send_photo",
            )
        except Exception:
            await _with_retry(
                lambda: bot.send_message(
                    chat_id=channel_id,
                    text=caption,
                    parse_mode="HTML",
                    disable_web_page_preview=False,
                ),
                "send_message_after_photo_failure",
            )
    else:
        await _with_retry(
            lambda: bot.send_message(
                chat_id=channel_id,
                text=caption,
                parse_mode="HTML",
            ),
            "send_message",
        )

    await asyncio.sleep(SLEEP_BETWEEN_MESSAGES)

    tts_text = f"{article_data['title_ar']}. {article_data['summary_ar']}"
    audio_path = await text_to_speech(tts_text)
    if audio_path:
        try:
            with open(audio_path, "rb") as audio_file:
                await _with_retry(
                    lambda: bot.send_voice(
                        chat_id=channel_id,
                        voice=audio_file,
                        caption="🎧 استمع للخبر",
                    ),
                    "send_voice",
                )
        except Exception as exc:
            print(f"[Telegram] Failed to send voice message: {exc}")
        finally:
            await cleanup_audio(audio_path)
    else:
        await _with_retry(
            lambda: bot.send_message(
                chat_id=channel_id,
                text="🎧 الصوت غير متاح لهذا الخبر",
            ),
            "send_tts_unavailable_message",
        )
