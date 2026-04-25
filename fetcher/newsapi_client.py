import httpx
from config import NEWS_API_KEY

TECH_KEYWORDS = "artificial intelligence OR machine learning OR software release OR tech startup"

async def fetch_newsapi_articles(page_size: int = 10) -> list[dict]:
    if not NEWS_API_KEY:
        return []
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(
                "https://newsapi.org/v2/everything",
                params={
                    "q":        TECH_KEYWORDS,
                    "language": "en",
                    "sortBy":   "publishedAt",
                    "pageSize": page_size,
                    "apiKey":   NEWS_API_KEY,
                },
            )
            data = resp.json()
            articles = []
            for art in data.get("articles", []):
                articles.append({
                    "title":     art.get("title", ""),
                    "url":       art.get("url", ""),
                    "summary":   art.get("description", ""),
                    "image":     art.get("urlToImage"),
                    "published": None,
                    "source":    art.get("source", {}).get("name", "NewsAPI"),
                    "category":  "newsapi",
                })
            return articles
    except Exception as e:
        print(f"[NewsAPI] خطأ: {e}")
        return []
