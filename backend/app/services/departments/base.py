from __future__ import annotations

from app.models import AgentConfig, ChatMessage
from app.services.llm_client import OpenAICompatibleClient


class DepartmentService:
    def __init__(self, agent: AgentConfig, llm_client: OpenAICompatibleClient | None = None):
        self.agent = agent
        self.llm_client = llm_client or OpenAICompatibleClient()

    def build_response(self, channel_id: str, instruction: str, history: list[ChatMessage]) -> ChatMessage:
        if not self.agent.api_key:
            return self._misconfigured(channel_id)

        return ChatMessage(
            channel_id=channel_id,
            sender_type="agent",
            sender_name=self.agent.name,
            agent_id=self.agent.id,
            role=self.agent.role,
            content=self.compose(instruction, history),
        )

    async def build_ai_response(self, channel_id: str, instruction: str, history: list[ChatMessage]) -> ChatMessage:
        if not self.agent.api_key:
            return self._misconfigured(channel_id)

        system_prompt = self.system_prompt(instruction)
        content = await self.llm_client.complete(self.agent, system_prompt, history)
        status = "error" if content.lower().startswith("provider error") else "sent"
        return ChatMessage(
            channel_id=channel_id,
            sender_type="agent",
            sender_name=self.agent.name,
            agent_id=self.agent.id,
            role=self.agent.role,
            status=status,
            content=content,
        )

    def _misconfigured(self, channel_id: str) -> ChatMessage:
        return ChatMessage(
            channel_id=channel_id,
            sender_type="agent",
            sender_name=self.agent.name,
            agent_id=self.agent.id,
            role=self.agent.role,
            status="misconfigured",
            content=f"{self.agent.name} belum bisa dipanggil karena API key belum dikonfigurasi.",
        )

    def system_prompt(self, instruction: str) -> str:
        competencies = ", ".join(self.agent.competencies) or self.agent.department
        return (
            f"Kamu adalah {self.agent.name}, role {self.agent.role} di departemen {self.agent.department}. "
            f"Goal: {self.agent.goal or 'membantu founder membuat keputusan terbaik'}. "
            f"Kompetensi: {competencies}. Jawab dalam bahasa Indonesia, singkat, praktis, dan sesuai kompetensimu. "
            f"Arahan founder saat ini: {instruction}"
        )

    def compose(self, instruction: str, history: list[ChatMessage]) -> str:
        raise NotImplementedError


def recent_context(history: list[ChatMessage]) -> str:
    if not history:
        return "belum ada konteks sebelumnya"
    return history[-1].content[:180]
