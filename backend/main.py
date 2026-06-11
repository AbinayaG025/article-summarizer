from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import re

from scraper import fetch_article
from agent import run_agent

app = FastAPI(title="Article Summarizer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class URLRequest(BaseModel):
    url: str


async def search_wikipedia(keywords: list) -> list:
    results = []
    seen_titles = set()

    # Use all 6 keywords, try each one
    async with httpx.AsyncClient(timeout=15) as client:
        for keyword in keywords:
            try:
                resp = await client.get(
                    "https://en.wikipedia.org/w/api.php",
                    params={
                        "action": "query",
                        "list": "search",
                        "srsearch": keyword,
                        "format": "json",
                        "srlimit": 3,
                        "utf8": 1,
                    },
                    headers={
                        "User-Agent": "ArticleSummarizer/1.0 (student project) Python/httpx",
                        "Accept": "application/json",
                    }
                )

                print(f"Wikipedia status for '{keyword}': {resp.status_code}")

                if resp.status_code != 200:
                    print(f"  Response: {resp.text[:100]}")
                    continue

                data = resp.json()
                items = data.get("query", {}).get("search", [])
                print(f"  Found {len(items)} results")

                for item in items:
                    title = item.get("title", "")
                    if title in seen_titles:
                        continue
                    seen_titles.add(title)
                    snippet = re.sub(r'<[^>]+>', '', item.get("snippet", ""))
                    results.append({
                        "title": title,
                        "url": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                        "summary": snippet
                    })
                    if len(results) >= 4:
                        return results

            except Exception as e:
                print(f"Wiki error for '{keyword}': {e}")
                continue

    print(f"Total related articles found: {len(results)}")
    return results


@app.post("/summarize")
async def summarize_article(request: URLRequest):
    # Step 1: Scrape
    article = fetch_article(request.url)
    if "error" in article:
        raise HTTPException(status_code=400, detail=article["error"])

    # Step 2: Run agent
    agent_result = run_agent(article["text"])
    print(f"Keywords extracted: {agent_result['keywords']}")

    # Step 3: Wikipedia search
    related = await search_wikipedia(agent_result["keywords"])
    print(f"Related articles returned: {len(related)}")

    return {
        "title": article["title"],
        "summary": agent_result["summary"],
        "keywords": agent_result["keywords"],
        "related_articles": related
    }


@app.get("/")
def health():
    return {"status": "Backend is running!"}