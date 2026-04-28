import httpx
import pytest

from app.models import AgentConfig, ChatMessage
from app.services.llm_client import OpenAICompatibleClient


class FakeTransport(httpx.AsyncBaseTransport):
    def __init__(self):
        self.request = None

    async def handle_async_request(self, request):
        self.request = request
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "Jawaban AI asli"}}]},
            request=request,
        )


@pytest.mark.asyncio
async def test_llm_client_uses_agent_endpoint_model_and_key():
    transport = FakeTransport()
    client = OpenAICompatibleClient(http_client=httpx.AsyncClient(transport=transport))
    agent = AgentConfig(
        id="finance",
        name="Finance Agent",
        department="Finance",
        role="FIN",
        endpoint="https://openrouter.ai/api/v1",
        api_key="agent-secret",
        model="openai/gpt-4o-mini",
    )

    content = await client.complete(agent, "System prompt", [ChatMessage(channel_id="general", sender_type="user", content="Halo")])

    assert content == "Jawaban AI asli"
    assert str(transport.request.url) == "https://openrouter.ai/api/v1/chat/completions"
    assert transport.request.headers["authorization"] == "Bearer agent-secret"
    assert b'"model":"openai/gpt-4o-mini"' in await transport.request.aread()


@pytest.mark.asyncio
async def test_llm_client_returns_error_message_on_provider_failure():
    async def handler(request):
        return httpx.Response(500, json={"error": "provider down"}, request=request)

    client = OpenAICompatibleClient(http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    agent = AgentConfig(id="ceo", name="CEO", department="Executive", role="CEO", api_key="secret")

    content = await client.complete(agent, "System prompt", [])

    assert "provider error" in content.lower()
