from app.core.config import settings

def get_ai_provider():
    """
    Factory function to get the configured AI provider.
    """
    provider_name = settings.AI_PROVIDER.lower()
    if provider_name == "gemini":
        from .gemini_provider import GeminiProvider
        return GeminiProvider()
    # Add other providers here as needed
    # elif provider_name == "openai":
    #     from .openai_provider import OpenAIProvider
    #     return OpenAIProvider()
    else:
        raise ValueError(f"Unsupported AI provider: {provider_name}")
