import os
import re
import tempfile

import edge_tts

from config import TTS_VOICE

REPLACEMENTS = {
    " AI ": " الذكاء الاصطناعي ",
    " API ": " واجهة برمجية ",
    " GPU ": " معالج رسومي ",
    " CPU ": " معالج مركزي ",
    " LLM ": " نموذج لغوي ",
    " OS ": " نظام تشغيل ",
    " SDK ": " مجموعة تطوير ",
}


def clean_for_tts(text: str) -> str:
    clean_text = text or ""
    for eng, ar in REPLACEMENTS.items():
        clean_text = clean_text.replace(eng, ar)

    clean_text = re.sub(r"[#🔗📌🎧✅❌🔄📨]", "", clean_text)
    clean_text = re.sub(r"https?://\S+", "", clean_text)
    return clean_text.strip()


async def text_to_speech(text: str) -> str | None:
    try:
        clean_text = clean_for_tts(text)
        tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        tmp.close()
        communicate = edge_tts.Communicate(clean_text, TTS_VOICE)
        await communicate.save(tmp.name)
        return tmp.name
    except Exception as exc:
        print(f"[TTS] Synthesis failed: {exc}")
        return None


async def cleanup_audio(path: str):
    try:
        os.unlink(path)
    except Exception:
        pass
