import re
import json
from pathlib import Path
from firecrawl import Firecrawl
from firecrawl.v2.types import ScrapeOptions
from app.config import settings


# ─── Init Firecrawl ───────────────────────────────────────────────────────────

app = Firecrawl(api_key=settings.FIRECRAWL_API_KEY.get_secret_value())


# ─── Custom Exception ─────────────────────────────────────────────────────────

class PageProcessingError(Exception):
    pass


# ─── Clean Text ───────────────────────────────────────────────────────────────

def clean_markdown(text: str) -> str:
    # remove html tags
    text = re.sub(r"<[^>]+>", "", text)

    # remove markdown images
    text = re.sub(r"!\[.*?\]\(.*?\)", "", text)

    # remove markdown links — keep text, remove url
    text = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", text)

    # remove markdown headers
    text = re.sub(r"#{1,6}\s+", "", text)

    # remove bold and italic
    text = re.sub(r"\*{1,2}|_{1,2}", "", text)

    # remove horizontal rules
    text = re.sub(r"(-{3,}|\*{3,})", "", text)

    # remove code blocks
    text = re.sub(r"```[\s\S]*?```", "", text)

    # remove inline code
    text = re.sub(r"`[^`]+`", "", text)

    # remove bare urls
    text = re.sub(r"https?://\S+", "", text)

    # remove html entities
    text = re.sub(r"&[a-zA-Z]+;", "", text)

    # remove unicode symbols
    text = re.sub(r"[©®™•·→←↑↓★☆♦♠♣♥]", "", text)

    # remove non ascii characters
    text = text.encode("ascii", "ignore").decode("ascii")

    # remove special punctuation
    text = re.sub(r"[|\\^~`<>{}[\]()]", "", text)

    # remove extra whitespace and blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()


# ─── Extract Domain ───────────────────────────────────────────────────────────

def extract_domain(url: str) -> str:
    match = re.search(r"https?://(?:www\.)?([^/]+)", url)
    return match.group(1) if match else url


# ─── Validate Page ────────────────────────────────────────────────────────────

def is_valid_page(content: str, min_length: int = 100) -> bool:
    return bool(content and len(content.strip()) >= min_length)


# ─── Process Page ─────────────────────────────────────────────────────────────

def process_page(page) -> dict:
    raw_markdown = getattr(page, "markdown", None)
    metadata = getattr(page, "metadata", None)

    if not raw_markdown:
        raise PageProcessingError("No markdown content found")

    cleaned_content = clean_markdown(raw_markdown)

    if not is_valid_page(cleaned_content):
        raise PageProcessingError("Content too short or invalid")

    source_url = getattr(metadata, "source_url", "") or ""
    title = getattr(metadata, "title", "Untitled") or "Untitled"
    description = getattr(metadata, "description", "") or ""

    return {
        "url":         source_url,
        "title":       title,
        "description": description,
        "source":      extract_domain(source_url),
        "content":     cleaned_content,
    }


# ─── Crawl Website ────────────────────────────────────────────────────────────

def crawl_website(url: str, max_pages: int = 10) -> list[dict]:
    print(f"🔍 Crawling: {url}")

    response = app.crawl(
    url,
    limit=max_pages,
    scrape_options=ScrapeOptions(formats=["markdown"])
)

    pages = []

    for page in response.data:
        try:
            processed = process_page(page)
            pages.append(processed)
            print(f"✅ {processed['title']} — {processed['url']}")

        except PageProcessingError as e:
            print(f" Skipping page — {e}")
            continue

    print(f"\n Total pages crawled: {len(pages)}")
    return pages


# ─── Save to JSON ─────────────────────────────────────────────────────────────

def save_to_json(
    pages: list[dict],
    output_path: str = "ingestion/crawled_data.json"
) -> None:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(pages, f, indent=2, ensure_ascii=False)
    print(f"💾 Saved {len(pages)} pages → {output_path}")


# ─── Load from JSON ───────────────────────────────────────────────────────────

def load_from_json(
    input_path: str = "ingestion/crawled_data.json"
) -> list[dict]:
    if not Path(input_path).exists():
        raise FileNotFoundError(f"No crawled data found at {input_path}")
    with open(input_path, "r", encoding="utf-8") as f:
        pages = json.load(f)
    print(f"Loaded {len(pages)} pages from {input_path}")
    return pages