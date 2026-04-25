import json
import re
import asyncio
from groq import AsyncGroq
from config import GROQ_API_KEY

client = AsyncGroq(api_key=GROQ_API_KEY)

# llama-3.3-70b-versatile: أفضل نموذج مجاني للعربية على Groq
MODEL = "llama-3.3-70b-versatile"

PROMPT_TEMPLATE = """أنت محرر أخبار تقنية عربي محترف. لديك خبر تقني بالإنجليزية.
أعطني JSON فقط — بدون أي نص إضافي — بهذا الشكل بالضبط:
{{
  "title_ar": "عنوان مترجم جذاب بالعربية (لا تترجم: OpenAI, Google, Apple, Microsoft, API, SDK, GPU, CPU, LLM, GPT)",
  "summary_ar": "ملخص 3-4 جمل بالعربية بأسلوب صحفي واضح",
  "image_keyword": "single english keyword for image search",
  "hashtags": "#ذكاء_اصطناعي #تقنية #برمجة"
}}

العنوان الأصلي: {title}
المحتوى: {content}"""


async def translate_article(title: str, content: str, retries: int = 3) -> dict | None:
    for attempt in range(retries):
        try:
            if attempt > 0:
                wait = 15 * attempt
                print(f"[Translator] انتظار {wait}s قبل المحاولة {attempt+1}...")
                await asyncio.sleep(wait)

            response = await client.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": PROMPT_TEMPLATE.format(
                            title=title,
                            content=content[:2000]
                        )
                    }
                ],
                temperature=0.3,
                max_tokens=512,
            )

            text = response.choices[0].message.content.strip()
            text = re.sub(r"```json|```", "", text).strip()
            return json.loads(text)

        except json.JSONDecodeError:
            print(f"[Translator] فشل تحليل JSON: {title[:40]}")
            return None
        except Exception as e:
            err = str(e)
            if "429" in err or "rate_limit" in err.lower():
                print(f"[Translator] Rate limit — محاولة {attempt+1}/{retries}")
                if attempt == retries - 1:
                    return None
            else:
                print(f"[Translator] خطأ: {e}")
                return None
    return None