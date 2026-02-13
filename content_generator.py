import os
import json
from openai import OpenAI

# Read key from environment (SAFE)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("❌ OPENAI_API_KEY not found. Export it in environment variables.")

# Create client
client = OpenAI(api_key=OPENAI_API_KEY)


def generate_content(topic, prompt):
    system_prompt = f"""
You are generating content for a YouTube Shorts channel called "OopsPython".

Topic key: {topic}
Topic description: {prompt}

Return ONLY valid JSON in this exact format:

{{
  "hook": "short curiosity-driven question",
  "wrong_code": "short Python code example with a bug",
  "fixed_code": "correct Python code",
  "explanation": "2-3 simple sentences explaining why it fails and how to fix it",
  "cta": "short call to action"
}}

Rules:
- Output JSON only
- No markdown
- No extra text
- Python code must be realistic
- Keep everything short
"""

    def call_model():
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=system_prompt
        )
        return response.output_text.strip()

    raw = call_model()

    if not raw:
        raise ValueError("❌ Empty response from OpenAI")

    # remove markdown fences if present
    if raw.startswith("```"):
        raw = raw.strip("`").strip()
        raw = raw.replace("json", "", 1).strip()

    try:
        return json.loads(raw)

    except json.JSONDecodeError:
        print("⚠️ JSON parse failed. Retrying once...")
        raw = call_model()

        if raw.startswith("```"):
            raw = raw.strip("`").strip()
            raw = raw.replace("json", "", 1).strip()

        try:
            return json.loads(raw)

        except json.JSONDecodeError:
            print("❌ RAW AI RESPONSE (FINAL FAILURE):")
            print(raw)
            raise
