import asyncio
import os
import tempfile
import unittest

from database import db_handler
from publisher.telegram_bot import format_post
from publisher.tts_engine import clean_for_tts


class BotSmokeTests(unittest.TestCase):
    def test_format_post_escapes_html(self):
        post = format_post(
            'خبر <عاجل>',
            'وصف & تفاصيل',
            'Example "Source"',
            "https://example.com/?a=1&b=2",
            "#تقنية",
        )
        self.assertIn("&lt;عاجل&gt;", post)
        self.assertIn("وصف &amp; تفاصيل", post)
        self.assertIn('href="https://example.com/?a=1&amp;b=2"', post)

    def test_clean_for_tts_rewrites_keywords_and_urls(self):
        cleaned = clean_for_tts(" AI uses API on https://example.com ")
        self.assertNotIn("https://", cleaned)
        self.assertIn("الذكاء الاصطناعي", cleaned)
        self.assertIn("واجهة برمجية", cleaned)

    def test_db_roundtrip(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            original_path = db_handler.DB_PATH
            try:
                db_handler.DB_PATH = os.path.join(temp_dir, "test.db")
                db_handler.init_db()
                self.assertFalse(db_handler.is_published("https://example.com/1"))
                db_handler.mark_published("https://example.com/1", "Title", "Source")
                self.assertTrue(db_handler.is_published("https://example.com/1"))
                self.assertIn("Title", db_handler.get_recent_titles())
            finally:
                db_handler.DB_PATH = original_path


class AsyncSmokeTests(unittest.IsolatedAsyncioTestCase):
    async def test_cleanup_audio_ignores_missing_file(self):
        from publisher.tts_engine import cleanup_audio

        await cleanup_audio("missing-file.mp3")


if __name__ == "__main__":
    unittest.main()
