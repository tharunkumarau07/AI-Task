import os
import re


PROMPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prompts")


def load_prompt(filename: str) -> str:
    """Loads a prompt template from the prompts/ directory."""
    path = os.path.join(PROMPTS_DIR, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Prompt file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def sanitize_input(text: str) -> str:
    """Strips dangerous characters from user input."""
    # Remove null bytes, trim whitespace
    text = text.replace("\x00", "").strip()
    # Collapse multiple newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text


def format_budget(budget_str: str) -> str:
    """Normalizes budget strings to a readable format."""
    if not budget_str:
        return "Not specified"
    budget_str = budget_str.strip().upper()
    # Convert shorthand like 5K → $5,000
    match = re.match(r'\$?(\d+\.?\d*)([KMB]?)', budget_str)
    if match:
        amount, suffix = match.groups()
        multiplier = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(suffix, 1)
        value = float(amount) * multiplier
        return f"${value:,.0f}"
    return budget_str


def is_high_intent_message(message: str) -> bool:
    """Quick rule-based check for high-intent signals in the message."""
    high_intent_keywords = [
        "asap", "urgent", "immediately", "right away", "as soon as",
        "approved budget", "ready to buy", "let's start", "move forward",
        "contract", "purchase", "deal"
    ]
    lower = message.lower()
    return any(kw in lower for kw in high_intent_keywords)
