"""
LLM setup for Qwen 30B
"""
from langchain_openai import ChatOpenAI
from core.config import (
    LLM_MODEL,
    LLM_BASE_URL,
    LLM_API_KEY,
    LLM_TEMPERATURE,
    LLM_MAX_TOKENS,
    LLM_TIMEOUT,
    LLM_MAX_RETRIES,
)


def get_llm():
    """
    Get configured LLM instance for Qwen 30B.
    Temperature is set to 0.0 for accurate tool calling.
    """
    return ChatOpenAI(
        model=LLM_MODEL,
        base_url=LLM_BASE_URL,
        api_key=LLM_API_KEY,
        temperature=LLM_TEMPERATURE,
        max_tokens=LLM_MAX_TOKENS,
        # Connection settings for external/slow servers
        request_timeout=LLM_TIMEOUT,
        max_retries=LLM_MAX_RETRIES,
    )
