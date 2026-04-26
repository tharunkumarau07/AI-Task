import asyncio
import logging
from ai.classifier import classify_lead
from ai.responder import generate_response

logger = logging.getLogger(__name__)

MAX_RETRIES = 2
RETRY_DELAY = 1.0 
TIMEOUT_SECONDS = 15


async def with_retry(func, *args, retries=MAX_RETRIES, delay=RETRY_DELAY):
    """
    Wraps an async function with retry logic and timeout handling.

    Args:
        func: Async callable
        *args: Arguments to pass to func
        retries: Number of retry attempts
        delay: Seconds to wait between retries

    Returns:
        Result of func, or None if all retries fail
    """
    last_error = None

    for attempt in range(1, retries + 2):  # +1 for the initial attempt
        try:
            result = await asyncio.wait_for(func(*args), timeout=TIMEOUT_SECONDS)
            if attempt > 1:
                logger.info(f"Succeeded on attempt {attempt}")
            return result

        except asyncio.TimeoutError:
            last_error = f"Timeout after {TIMEOUT_SECONDS}s"
            logger.warning(f"Attempt {attempt} timed out.")

        except Exception as e:
            last_error = str(e)
            logger.warning(f"Attempt {attempt} failed: {e}")

        if attempt <= retries:
            logger.info(f"Retrying in {delay}s...")
            await asyncio.sleep(delay)

    logger.error(f"All {retries + 1} attempts failed. Last error: {last_error}")
    return None


def fallback_classification() -> dict:
    """Rule-based fallback classification when LLM is unavailable."""
    return {
        "category": "WARM",
        "reason": "Fallback classification: LLM unavailable. Defaulting to WARM for manual review."
    }


def fallback_response(lead_data: dict, classification: dict) -> str:
    """Template-based fallback response when LLM is unavailable."""
    name = lead_data.get("name", "there")
    category = classification.get("category", "WARM")

    templates = {
        "HOT": f"Hi {name}, thank you for reaching out! We'd love to connect urgently. Please reply to this email or call us directly.",
        "WARM": f"Hi {name}, thanks for your interest! We'll be in touch soon with more details tailored to your needs.",
        "COLD": f"Hi {name}, thank you for reaching out. We've noted your inquiry and will share some helpful resources shortly."
    }

    return templates.get(category, templates["WARM"])


async def safe_classify(lead_data: dict) -> dict:
    """Classify with retry + fallback to rule-based."""
    result = await with_retry(classify_lead, lead_data)
    if result is None:
        logger.warning("Using fallback classification.")
        return fallback_classification()
    return result


async def safe_respond(lead_data: dict, classification: dict) -> str:
    """Generate response with retry + fallback to template."""
    result = await with_retry(generate_response, lead_data, classification)
    if result is None:
        logger.warning("Using fallback response template.")
        return fallback_response(lead_data, classification)
    return result
