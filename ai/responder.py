from services.llm_service import call_llm
from utils.helpers import load_prompt


async def generate_response(lead_data: dict, classification: dict) -> str:
    """
    Generates a personalized sales response based on lead data and classification.

    Args:
        lead_data: dict with lead info (name, message, budget, etc.)
        classification: dict with 'category' and 'reason'

    Returns:
        A human-like response string
    """
    prompt_template = load_prompt("response.txt")

    category = classification.get("category", "WARM")
    reason = classification.get("reason", "")

    # Tone mapping per category
    tone_map = {
        "HOT": "urgent, enthusiastic, and action-oriented. Offer immediate next steps.",
        "WARM": "friendly, helpful, and encouraging. Invite them to learn more.",
        "COLD": "informative, professional, and low-pressure. Offer resources."
    }
    tone = tone_map.get(category, tone_map["WARM"])

    user_prompt = f"""
{prompt_template}

Lead Details:
- Name: {lead_data.get('name', 'there')}
- Message: {lead_data.get('message', '')}
- Budget: {lead_data.get('budget', 'Not specified')}
- Timeline: {lead_data.get('timeline', 'Not specified')}
- Company: {lead_data.get('company', '')}

Classification: {category}
Reason: {reason}
Tone: {tone}

Write a short, personalized response (2–4 sentences). 
Start with their name. Do not use placeholders like [Your Name].
"""

    response = await call_llm(
        user_prompt,
        system="You are a friendly, professional sales representative writing outreach emails."
    )

    return response.strip()
