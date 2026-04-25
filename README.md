# 🤖 Tech News Bot — بوت أخبار التقنية العربي

بوت تليغرام يجلب أخبار التقنية من مصادر RSS عالمية، يترجمها للعربية بـ Gemini،
ويرسلها مع صورة وتعليق صوتي عراقي إلى قناة تليغرام — تلقائياً 24/7.

## ⚡ التشغيل السريع

```bash
# 1. نسخ متغيرات البيئة
cp .env.example .env
# عدّل .env بالمفاتيح الحقيقية

# 2. تثبيت المكتبات
pip install -r requirements.txt

# 3. تشغيل البوت
python main.py
```

## 📋 المتطلبات

| الخدمة | الرابط | الحد المجاني |
|--------|--------|-------------|
| Telegram Bot | @BotFather | مجاني |
| Gemini API | aistudio.google.com | 1500 طلب/يوم |
| NewsAPI | newsapi.org | 100 طلب/يوم |
| Unsplash API | unsplash.com/developers | 50 طلب/ساعة |

## 🏗️ هيكل المشروع

```
tech_news_bot/
├── main.py              ← نقطة البدء
├── config.py            ← الإعدادات
├── fetcher/             ← جلب الأخبار (RSS + NewsAPI)
├── processor/           ← الترجمة، الصور، منع التكرار
├── publisher/           ← النشر على تليغرام + TTS
└── database/            ← SQLite
```

## 🔐 الأمان

- لا ترفع `.env` على GitHub أبداً (موجود في `.gitignore`)
- استخدم متغيرات البيئة في منصة الاستضافة بدلاً من `.env`

## 🚀 الاستضافة على HeavenCloud

1. ارفع المشروع على GitHub (بدون `.env`)
2. أنشئ Server جديد → Python
3. Startup command: `pip install -r requirements.txt && python main.py`
4. أضف متغيرات البيئة في لوحة التحكم
