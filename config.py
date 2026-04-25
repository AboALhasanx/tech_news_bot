import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN   = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHANNEL_ID  = os.getenv("TELEGRAM_CHANNEL_ID")
GEMINI_API_KEY       = os.getenv("GEMINI_API_KEY")
NEWS_API_KEY         = os.getenv("NEWS_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
UNSPLASH_ACCESS_KEY  = os.getenv("UNSPLASH_ACCESS_KEY")

FETCH_INTERVAL_MINUTES = int(os.getenv("FETCH_INTERVAL_MINUTES", 20))
MAX_ARTICLES_PER_CYCLE = int(os.getenv("MAX_ARTICLES_PER_CYCLE", 3))

# صوت TTS الافتراضي (عراقي ذكوري)
TTS_VOICE = "ar-IQ-BasselNeural"

# حذف سجلات قاعدة البيانات الأقدم من X أيام
DB_RETENTION_DAYS = 7

# فترة انتظار (ثواني) بين الأخبار لتجنب rate-limit
SLEEP_BETWEEN_ARTICLES = 5
SLEEP_BETWEEN_MESSAGES = 2
