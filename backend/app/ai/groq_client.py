"""Groq client wrapper with robust error handling and dynamic fallbacks."""
import logging
from typing import List, Dict, Any, Optional
from openai import OpenAI, APIStatusError
from app.config import settings

logger = logging.getLogger(__name__)

# Comprehensive list of models. We will try them in order until one works.
# Includes the newest Aug 2026 replacements and classic stable models.
FALLBACK_MODELS = [
    "openai/gpt-oss-120b",      # Newest recommended replacement (Aug 2026)
    "qwen/qwen3-32b",           # Recommended alternative (Aug 2026)
    "llama3-70b-8192",          # Classic, highly stable 70B model
    "llama-3.3-70b-versatile",  # Previous standard (may still work for some keys)
    "llama-3.1-8b-instant",     # Previous fast model
    "gemma2-9b-it",             # Very stable Google model on Groq
    "mixtral-8x7b-32768",       # Very stable Mistral model
]


def get_groq_client() -> OpenAI:
    api_key = settings.groq_api_key
    if not api_key or api_key in ("your_groq_api_key_here", "xxxx", ""):
        raise RuntimeError(
            "GROQ_API_KEY is missing or invalid. "
            "Please check your backend/.env file and ensure there are no quotes around the key."
        )
    
    logger.info(f"✅ Groq Client initialized. API Key starts with: {api_key[:6]}...")
    
    return OpenAI(
        api_key=api_key,
        base_url=settings.groq_base_url,
    )


def chat_completion(
    messages: List[Dict[str, str]],
    tools: Optional[List[Dict[str, Any]]] = None,
    temperature: float = 0.2,
    max_tokens: int = 2000,
) -> Dict[str, Any]:
    client = get_groq_client()
    
    # Build list of models to try: configured model first, then fallbacks
    models_to_try = []
    if settings.groq_model and settings.groq_model not in FALLBACK_MODELS:
        models_to_try.append(settings.groq_model)
    
    for m in FALLBACK_MODELS:
        if m not in models_to_try:
            models_to_try.append(m)
            
    logger.info(f"🔄 Will attempt Groq models in this order: {models_to_try}")
    
    last_error = None
    for model in models_to_try:
        kwargs: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        try:
            logger.info(f"📡 Calling Groq API with model: '{model}'")
            response = client.chat.completions.create(**kwargs)
            
            if model != settings.groq_model:
                logger.warning(f"⚠️ Successfully fell back to model: '{model}'")
                
            choice = response.choices[0].message
            return {
                "content": choice.content or "",
                "tool_calls": [
                    {"id": tc.id, "name": tc.function.name, "arguments": tc.function.arguments}
                    for tc in (choice.tool_calls or [])
                ],
            }
            
        except APIStatusError as e:
            last_error = e
            # Catch 404 (Not Found) AND 400 (Bad Request / Decommissioned)
            # This fixes the bug where string matching failed.
            if e.status_code in (404, 400):
                logger.warning(f"❌ Model '{model}' returned HTTP {e.status_code}. Trying next fallback...")
                continue
            else:
                # If it's 429 (Rate Limit) or 500 (Server Error), fail immediately
                logger.error(f"💥 Groq API status error ({e.status_code}) with model '{model}': {e.message}")
                raise
        except Exception as e:
            logger.error(f"💥 Unexpected error with model '{model}': {e}")
            raise

    # If all models fail
    raise RuntimeError(
        f"Failed to connect to Groq API with any available model. "
        f"Last error: {last_error}. "
        "Please verify your GROQ_API_KEY is valid."
    )