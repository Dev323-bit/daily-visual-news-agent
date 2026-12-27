import json
import re
from dotenv import load_dotenv
from google import genai

# 1. Load GEMINI_API_KEY from your .env file
load_dotenv()

# 2. Connect to Gemini (automatically reads GEMINI_API_KEY)
client = genai.Client()
MODEL_NAME = "gemini-3.5-flash-lite"


def generate_captions(articles: list[dict]) -> list[dict]:
    """Adds a short, punchy 1-liner 'caption' to each article using ONE batched AI call."""
    if not articles:
        return articles

    # Build a compact numbered list so the AI only reads what it needs
    payload = [
        {"id": i, "topic": a["topic"], "title": a["title"], "summary": a["summary"]}
        for i, a in enumerate(articles)
    ]

    prompt = (
        "You are a sharp news editor for a visual mobile feed (like Instagram/Pinterest). "
        "For each article below, write ONE punchy, plain-English caption (max 15 words) "
        "explaining why it matters. No clickbait, no hashtags, no emojis.\n"
        "Return ONLY a valid JSON array where each item is {\"id\": <number>, \"caption\": \"...\"}.\n\n"
        f"Articles:\n{json.dumps(payload, ensure_ascii=False)}"
    )

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        raw_text = response.text.strip()

        # Strip ```json ... ``` markdown fences if the model adds them
        raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.DOTALL).strip()
        captions_map = {item["id"]: item["caption"] for item in json.loads(raw_text)}

        for i, article in enumerate(articles):
            article["caption"] = captions_map.get(i, article["title"])

    except Exception as e:
        print(f"  [AI caption fallback triggered: {e}]")
        for article in articles:
            article["caption"] = article["title"]

    return articles


if __name__ == "__main__":
    from fetch_news import fetch_articles

    # Test on just 2 topics (6 articles total) first
    sample = fetch_articles(selected_topics=["AI", "Cricket"], limit_per_topic=3)
    enriched = generate_captions(sample)

    print(f"\nGenerated captions for {len(enriched)} articles:\n")
    for item in enriched:
        print(f"[{item['topic']}] {item['title']}")
        print(f"  Caption: {item['caption']}\n")
