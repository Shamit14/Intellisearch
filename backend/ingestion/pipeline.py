import sys
from ingestion.crawl import crawl_website, save_to_json
from ingestion.embed import embed_pages, get_collection_stats
from pydantic import AnyHttpUrl


# ─── Run Pipeline

def run_pipeline(url: AnyHttpUrl, max_pages: int = 10) -> dict:
    print(f"\n{'='*50}")
    print(f"Starting IntelliSearch Pipeline")
    print(f"Target URL  : {url}")
    print(f"Max Pages   : {max_pages}")
    print(f"{'='*50}\n")

    # ─── Step 1: Crawl 

    print("Step 1 — Crawling website...")

    pages = crawl_website(url=url, max_pages=max_pages)

    if not pages:
        raise RuntimeError(
            f"No pages crawled from {url} — check the URL and try again"
        )

    save_to_json(pages)
    print(f"✅ Step 1 Done — {len(pages)} pages crawled\n")

    # ─── Step 2: Embed 

    print("Step 2 — Generating embeddings and storing in ChromaDB...")

    embed_pages(pages)

    print(f"✅ Step 2 Done\n")

    # ─── Stats 

    stats = get_collection_stats()

    print(f"\n{'='*50}")
    print(f"Pipeline Complete!")
    print(f"Collection  : {stats['collection_name']}")
    print(f"Total Chunks: {stats['total_chunks']}")
    print(f"Persisted at: {stats['persist_dir']}")
    print(f"{'='*50}\n")

    return {
        "url":             url,
        "pages_crawled":   len(pages),
        "total_chunks":    stats["total_chunks"],
        "collection_name": stats["collection_name"],
        "persist_dir":     stats["persist_dir"],
    }


# ─── Main 

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python pipeline.py <url> [max_pages]")
        print("Example: python pipeline.py https://espncricinfo.com 10")
        sys.exit(1)

    target_url = sys.argv[1]
    max_pages = int(sys.argv[2]) if len(sys.argv) > 2 else 10

    try:
        run_pipeline(url=target_url, max_pages=max_pages)
    except RuntimeError as e:
        print(f"\n Pipeline failed — {e}")
        sys.exit(1)