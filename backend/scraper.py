import requests
from bs4 import BeautifulSoup
import re

def fetch_article(url: str) -> dict:
    try:
        if url.startswith("http://"):
            url = url.replace("http://", "https://", 1)

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
        }

        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 404:
            return {"error": "Article not found (404). Try a different URL."}
        if response.status_code == 403:
            return {"error": "This website blocks scrapers. Try Wikipedia or a blog URL."}
        if response.status_code != 200:
            return {"error": f"Website returned error {response.status_code}. Try a different URL."}

        soup = BeautifulSoup(response.text, "html.parser")

        # Get title
        title = ""
        if soup.find("h1"):
            title = soup.find("h1").get_text(strip=True)
        elif soup.title:
            title = soup.title.string.strip()
        else:
            title = "Untitled Article"

        # Remove junk tags
        for tag in soup(["script", "style", "nav", "footer", "header",
                          "aside", "form", "noscript", "iframe",
                          "figure", "figcaption", "button", "sup", "table"]):
            tag.decompose()

        # Get paragraphs with proper spacing
        paragraphs = soup.find_all("p")
        good_paragraphs = []
        for p in paragraphs:
            # Use get_text with space separator to avoid words joining
            text = p.get_text(separator=" ", strip=True)
            # Remove citation numbers like [1], [2], [a], [b]
            text = re.sub(r'\[\w+\]', '', text)
            # Fix missing spaces after punctuation
            text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
            # Fix multiple spaces
            text = re.sub(r'\s+', ' ', text).strip()
            if len(text) > 80:
                good_paragraphs.append(text)

        text = " ".join(good_paragraphs)
        text = re.sub(r'\s+', ' ', text).strip()

        # Fallback to article/main tag
        if len(text) < 300:
            for tag_name in ["article", "main"]:
                found = soup.find(tag_name)
                if found:
                    t = found.get_text(separator=" ", strip=True)
                    t = re.sub(r'\[\w+\]', '', t)
                    t = re.sub(r'\s+', ' ', t).strip()
                    if len(t) > len(text):
                        text = t
                    break

        if len(text) < 100:
            return {"error": "Could not extract article text. Try Wikipedia or a blog post."}

        return {"title": title, "text": text[:5000]}

    except requests.exceptions.ConnectionError:
        return {"error": "Could not connect to the website."}
    except requests.exceptions.Timeout:
        return {"error": "The website took too long to respond. Try again."}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}