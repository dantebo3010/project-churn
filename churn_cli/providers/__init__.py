from . import gemini_provider, groq_provider, openai_provider

_REGISTRY = {
    "gemini": gemini_provider.GeminiProvider,
    "groq": groq_provider.GroqProvider,
    "openai": openai_provider.OpenAIProvider,
}


def get_provider(name: str):
    cls = _REGISTRY.get(name)
    if cls is None:
        raise ValueError(f"Unknown provider: {name}")
    return cls()