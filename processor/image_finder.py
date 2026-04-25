import httpx
from bs4 import BeautifulSoup

from config import UNSPLASH_ACCESS_KEY


async def get_og_image(url: str) -> str | None:
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            headers = {"User-Agent": "Mozilla/5.0 (compatible; TechNewsBot/1.0)"}
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            og = soup.find("meta", property="og:image")
            if og and og.get("content"):
                return og["content"]
    except Exception:
        pass
    return None


async def get_unsplash_image(keyword: str) -> str | None:
    if not UNSPLASH_ACCESS_KEY:
        return None

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                "https://api.unsplash.com/photos/random",
                params={"query": keyword or "technology", "orientation": "landscape"},
                headers={"Authorization": f"Client-ID {UNSPLASH_ACCESS_KEY}"},
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("urls", {}).get("regular")
    except Exception as exc:
        print(f"[Unsplash] Request failed: {exc}")
        return None


async def resolve_image(article_image: str | None, article_url: str, keyword: str) -> str | None:
    if article_image:
        return article_image

    og_image = await get_og_image(article_url)
    if og_image:
        return og_image

    return await get_unsplash_image(keyword)
