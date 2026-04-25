import os

from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
UNSPLASH_ACCESS_KEY = os.getenv("UNSPLASH_ACCESS_KEY")

FETCH_INTERVAL_MINUTES = int(os.getenv("FETCH_INTERVAL_MINUTES", 20))
MAX_ARTICLES_PER_CYCLE = int(os.getenv("MAX_ARTICLES_PER_CYCLE", 3))

# Default Arabic Iraqi TTS voice.
TTS_VOICE = "ar-IQ-BasselNeural"

# Remove database records older than this number of days.
DB_RETENTION_DAYS = 7

# Delays between actions to avoid rate limiting.
SLEEP_BETWEEN_ARTICLES = 5
SLEEP_BETWEEN_MESSAGES = 2
