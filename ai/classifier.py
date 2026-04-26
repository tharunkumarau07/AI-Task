import os
import json
from services.llm_service import call_llm
from utils.helpers import load_prompt


async def classify_lead(lead_data: dict) -> dict:
    prompt_template = load_prompt("classification.txt")

    # Build the user prompt with lead details
    user_prompt = f"""
{prompt_template}

Lead Information:
- Name: {lead_data.get('name', 'Unknown')}
- Message: {lead_data.get('message', '')}
- Budget: {lead_data.get('budget', 'Not specified')}
- Timeline: {lead_data.get('timeline', 'Not specified')}
- Company: {lead_data.get('company', 'Not specified')}
- Phone: {'Provided' if lead_data.get('phone') else 'Not provided'}

Respond ONLY with valid JSON in this format:
{{"category": "HOT", "reason": "Short explanation here"}}
"""

    raw = await call_llm(user_prompt, system="You are a lead classification expert. Always respond with valid JSON only.")

    try:
        result = json.loads(raw.strip())
        # Validate category
        if result.get("category") not in ["HOT", "WARM", "COLD"]:
            result["category"] = "WARM"  
        return result
    except json.JSONDecodeError:
        # Try to extract JSON from messy output
        import re
        match = re.search(r'\{.*?\}', raw, re.DOTALL)
        if match:
            return json.loads(match.group())
        return {"category": "WARM", "reason": "Could not parse classification, defaulting to WARM"}
