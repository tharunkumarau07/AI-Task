import os
import httpx
from dotenv import load_dotenv
load_dotenv() 

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"
DEFAULT_MODEL = "mistral-large-latest"
MAX_TOKENS = 1024


async def call_llm(user_prompt: str, system: str = "You are a helpful assistant.") -> str:
    """
    Calls the Mistral API and returns the response text.

    Args:
        user_prompt: The user message
        system: The system prompt

    Returns:
        Response string from the model
    """
    if not MISTRAL_API_KEY:
        raise EnvironmentError("MISTRAL_API_KEY not set in environment variables.")

    headers = {
        "Authorization": f"Bearer {MISTRAL_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": DEFAULT_MODEL,
        "max_tokens": MAX_TOKENS,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.7,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(MISTRAL_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    return data["choices"][0]["message"]["content"]

