import edge_tts
import tempfile
import os
import re
from config import TTS_VOICE

# استبدال اختصارات شائعة لتحسين نطق TTS
REPLACEMENTS = {
    " AI ":    " الذكاء الاصطناعي ",
    " API ":   " واجهة برمجية ",
    " GPU ":   " معالج رسومي ",
    " CPU ":   " معالج مركزي ",
    " LLM ":   " نموذج لغوي ",
    " OS ":    " نظام تشغيل ",
    " SDK ":   " مجموعة تطوير ",
}


def clean_for_tts(text: str) -> str:
    for eng, ar in REPLACEMENTS.items():
        text = text.replace(eng, ar)
    # إزالة الرموز التي تُشوّه الصوت
    text = re.sub(r"[#🔗📌🎧✅❌🔄📨]", "", text)
    text = re.sub(r"https?://\S+", "", text)
    return text.strip()


async def text_to_speech(text: str) -> str | None:
    """يعيد مسار ملف MP3 المؤقت، أو None عند الفشل"""
    try:
        clean = clean_for_tts(text)
        tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        tmp.close()
        communicate = edge_tts.Communicate(clean, TTS_VOICE)
        await communicate.save(tmp.name)
        return tmp.name
    except Exception as e:
        print(f"[TTS] خطأ: {e}")
        return None


async def cleanup_audio(path: str):
    try:
        os.unlink(path)
    except Exception:
        pass
