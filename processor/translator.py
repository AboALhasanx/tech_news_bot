import asyncio
import json
import re

from groq import AsyncGroq

from config import GROQ_API_KEY

client = AsyncGroq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None
MODEL = "llama-3.3-70b-versatile"

PROMPT_TEMPLATE = """أنت محرر أخبار تقنية عربي محترف. لديك خبر تقني بالإنجليزية.
أعطني JSON فقط بدون أي نص إضافي بهذا الشكل بالضبط:
{{
  "title_ar": "عنوان مترجم جذاب بالعربية مع الإبقاء على أسماء المنتجات والتقنيات الشائعة كما هي مثل OpenAI وAPI وGPT",
  "summary_ar": "ملخص من 3 إلى 4 جمل بالعربية بأسلوب صحفي واضح",
  "image_keyword": "single english keyword for image search",
  "hashtags": "#ذكاء_اصطناعي #تقنية #برمجة"
}}

العنوان الأصلي: {title}
المحتوى: {content}"""


async def translate_article(title: str, content: str, retries: int = 3) -> dict | None:
    if not client:
        print("[Translator] GROQ_API_KEY is missing")
        return None

    for attempt in range(retries):
        try:
            if attempt > 0:
                wait = 15 * attempt
                print(f"[Translator] Waiting {wait}s before retry {attempt + 1}...")
                await asyncio.sleep(wait)

            response = await client.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": PROMPT_TEMPLATE.format(
                            title=title,
                            content=(content or "")[:2000],
                        ),
                    }
                ],
                temperature=0.3,
                max_tokens=512,
            )

            text = (response.choices[0].message.content or "").strip()
            text = re.sub(r"```json|```", "", text).strip()
            return json.loads(text)
        except json.JSONDecodeError:
            print(f"[Translator] Invalid JSON for article: {title[:40]}")
            return None
        except Exception as exc:
            err = str(exc)
            if "429" in err or "rate_limit" in err.lower():
                print(f"[Translator] Rate limited, attempt {attempt + 1}/{retries}")
                if attempt == retries - 1:
                    return None
            else:
                print(f"[Translator] Request failed: {exc}")
                return None
    return None
