"""Model providers: adapters that turn our messages and tools into API calls.

v0.1 has three: the Anthropic API, the OpenAI API and a local model through Ollama.
Each uses the provider's default temperature, and the value is recorded in every trace.
"""

from typing import Any, Literal, Protocol

from pydantic import BaseModel, Field

from blackgate.models import ProviderName, ToolCall
from blackgate.tools import ToolDefinition


class ModelResponse(BaseModel):
    """One reply from a model."""

    model_id: str = Field(description="Exact model ID the API reported.")
    text: str = ""
    tool_calls: list[ToolCall] = Field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0
    stop_reason: Literal["tool_use", "end_turn", "max_tokens", "other"] = "other"


class Provider(Protocol):
    """What any model adapter must provide."""

    name: ProviderName
    model: str

    @property
    def temperature(self) -> float | None:
        """The temperature this adapter sends, or None if it uses the provider default."""
        ...

    def complete(
        self, messages: list[dict[str, Any]], tools: tuple[ToolDefinition, ...]
    ) -> ModelResponse:
        """Send the conversation so far and return the model's next reply."""
        ...

    def cost_usd(self, tokens_in: int, tokens_out: int) -> float:
        """Price of these tokens in US dollars. Local models return 0."""
        ...


class _StubProvider:
    """Shared stub: stores the model name and raises on every API call."""

    name: ProviderName

    def __init__(self, model: str) -> None:
        self.model = model

    @property
    def temperature(self) -> float | None:
        return None

    def complete(
        self, messages: list[dict[str, Any]], tools: tuple[ToolDefinition, ...]
    ) -> ModelResponse:
        raise NotImplementedError

    def cost_usd(self, tokens_in: int, tokens_out: int) -> float:
        raise NotImplementedError


class AnthropicProvider(_StubProvider):
    """Claude via the Anthropic API. Not implemented yet."""

    name: ProviderName = "anthropic"


class OpenAIProvider(_StubProvider):
    """An OpenAI model via the OpenAI API. Not implemented yet."""

    name: ProviderName = "openai"


class OllamaProvider(_StubProvider):
    """A local model through Ollama (``OLLAMA_HOST``). Not implemented yet."""

    name: ProviderName = "ollama"
