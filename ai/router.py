from enum import Enum


class ContentType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    VOICE = "voice"
    CODE = "code"


class TaskType(str, Enum):
    CLASSIFY = "classify"
    RESPOND = "respond"
    SUMMARIZE = "summarize"
    EMBED = "embed"


# Provider registry — swap in real providers as needed
PROVIDER_REGISTRY = {
    ContentType.TEXT: {
        "provider": "openai",
        "model": "claude-sonnet-4-20250514",
        "reason": "Best for text understanding and generation"
    },
    ContentType.IMAGE: {
        "provider": "openai",
        "model": "gpt-4o",
        "reason": "Multimodal support for image analysis"
    },
    ContentType.VIDEO: {
        "provider": "google",
        "model": "gemini-1.5-pro",
        "reason": "Long context window for video transcripts"
    },
    ContentType.VOICE: {
        "provider": "openai",
        "model": "whisper-1",
        "reason": "Best-in-class speech-to-text"
    },
    ContentType.CODE: {
        "provider": "anthropic",
        "model": "claude-3-5-sonnet-20241022",
        "reason": "Strong code reasoning and generation"
    },
}

TASK_MODEL_OVERRIDES = {
    TaskType.EMBED: {
        "provider": "openai",
        "model": "text-embedding-3-small",
        "reason": "Optimized for embeddings"
    },
    TaskType.SUMMARIZE: {
        "provider": "anthropic",
        "model": "claude-3-5-sonnet-20241022",
        "reason": "Excellent at concise summarization"
    }
}


def route_request(content_type: str = "text", task_type: str = None) -> dict:
    """
    Routes to the best AI provider based on content type and task.

    Args:
        content_type: Type of content ('text', 'image', 'video', 'voice', 'code')
        task_type: Specific task ('classify', 'respond', 'summarize', 'embed')

    Returns:
        dict with 'provider', 'model', and 'reason'
    """
    # Task-level override takes priority
    if task_type and task_type in TASK_MODEL_OVERRIDES:
        return TASK_MODEL_OVERRIDES[task_type]

    # Content-type routing
    ct = ContentType(content_type) if content_type in ContentType._value2member_map_ else ContentType.TEXT
    return PROVIDER_REGISTRY.get(ct, PROVIDER_REGISTRY[ContentType.TEXT])


def get_all_routes() -> dict:
    """Returns the full routing table for inspection."""
    return {
        "content_type_routes": {k.value: v for k, v in PROVIDER_REGISTRY.items()},
        "task_overrides": {k.value: v for k, v in TASK_MODEL_OVERRIDES.items()}
    }
