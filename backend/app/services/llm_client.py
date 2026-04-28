from __future__ import annotations

import json
from json import JSONDecodeError
from typing import Iterable

import httpx

from app.models import AgentConfig, ChatMessage


class OpenAICompatibleClient:
    def __init__(self, http_client: httpx.AsyncClient | None = None, timeout_seconds: float = 45.0):
        self.http_client = http_client
        self.timeout_seconds = timeout_seconds

    async def complete(self, agent: AgentConfig, system_prompt: str, history: Iterable[ChatMessage]) -> str:
        endpoint = agent.endpoint.rstrip("/")
        payload = {
            "model": agent.model,
            "temperature": agent.temperature,
            "max_tokens": agent.max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                *[self._message_to_openai(message) for message in history],
            ],
        }
        headers = {
            "Authorization": f"Bearer {agent.api_key}",
            "Content-Type": "application/json",
        }

        owns_client = self.http_client is None
        client = self.http_client or httpx.AsyncClient(timeout=self.timeout_seconds)
        try:
            response = await client.post(f"{endpoint}/chat/completions", headers=headers, content=json.dumps(payload, separators=(",", ":")))
            if response.status_code >= 400:
                return f"Provider error {response.status_code}: {response.text[:240]}"
            data = self._parse_response(response.text)
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            return content.strip() or "Provider mengembalikan respons kosong."
        except (httpx.HTTPError, JSONDecodeError, ValueError) as error:
            return f"Provider error: {error}"
        finally:
            if owns_client:
                await client.aclose()

    def _message_to_openai(self, message: ChatMessage) -> dict[str, str]:
        role = "assistant" if message.sender_type == "agent" else "user"
        name = message.sender_name.replace(" ", "_")[:64]
        return {"role": role, "name": name, "content": message.content}


    def _parse_response(self, text: str) -> dict:
        stripped = text.strip()
        try:
            return json.loads(stripped)
        except JSONDecodeError:
            pass

        for line in stripped.splitlines():
            candidate = line.strip()
            if candidate.startswith("data:"):
                candidate = candidate.removeprefix("data:").strip()
            if not candidate or candidate == "[DONE]":
                continue
            if candidate.startswith("{"):
                try:
                    return json.loads(candidate)
                except JSONDecodeError:
                    continue

        start = stripped.find("{")
        if start >= 0:
            decoder = json.JSONDecoder()
            data, _ = decoder.raw_decode(stripped[start:])
            return data
        raise ValueError("Provider response did not contain JSON chat completion data")
