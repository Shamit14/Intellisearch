import json
from pathlib import Path
from typing import List
from openai import AsyncOpenAI
from app.config import settings


# ─── Init Async LM Studio Client 

client = AsyncOpenAI(
    base_url=settings.LM_STUDIO_BASE_URL,
    api_key="lm-studio"
)


# ─── Load Prompts 

def load_prompts() -> dict:
    path = Path(__file__).parent.parent / "prompts.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


prompts = load_prompts()


# ─── Format Snippets 

def format_snippets(snippets: List[str]) -> str:
    return "\n\n".join(
        f"Result {i + 1}:\n{snippet}"
        for i, snippet in enumerate(snippets)
    )


# ─── Generate Insight 

async def generate_insight(
    query: str,
    snippets: List[str]
) -> str:
    if not snippets:
        return "No results found to generate insights."

    formatted_snippets = format_snippets(snippets)

    # combine system + user from prompts.json into single user message
    combined_prompt = (
        f"{prompts['insight']['system']}\n\n"
        f"{prompts['insight']['user'].format(query=query, snippets=formatted_snippets)}"
    )

    try:
        response = await client.chat.completions.create(
            model=settings.LM_STUDIO_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": combined_prompt
                }
            ],
            temperature=0.3,
            max_tokens=150,
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        raise RuntimeError(f"LM Studio insight generation failed: {e}")

   