class BaseProvider:
    """Common interface every provider (Gemini, Groq, OpenAI, ...) must implement."""

    def get_client(self):
        raise NotImplementedError

    def call_model(self, prompt: str) -> str | None:
        """Send a prompt to the model. Returns raw text response, or None on failure."""
        raise NotImplementedError