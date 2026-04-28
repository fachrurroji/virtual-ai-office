from __future__ import annotations

from app.models import AgentConfig, ChatMessage, DiscussionResult
from app.services.departments import AdminDepartment, CEODepartment, DepartmentService, FinanceDepartment, MarketingDepartment
from app.services.llm_client import OpenAICompatibleClient

KEYWORDS = {
    "ceo": {"strategi", "arah", "keputusan", "prioritas", "planning", "rencana", "ceo"},
    "finance": {"budget", "biaya", "uang", "harga", "revenue", "profit", "finance", "keuangan", "modal"},
    "marketing": {"marketing", "campaign", "pasar", "brand", "jualan", "customer", "iklan", "konten"},
    "admin": {"admin", "operasional", "jadwal", "notulen", "dokumen", "task", "rapi", "channel"},
}


class OfficeOrchestrator:
    def __init__(self, agents: list[AgentConfig], max_rounds: int = 2, llm_client: OpenAICompatibleClient | None = None):
        self.agents = agents
        self.max_rounds = max_rounds
        self.llm_client = llm_client

    def discuss(self, channel_id: str, instruction: str, history: list[ChatMessage]) -> DiscussionResult:
        services = [self._service_for(agent) for agent in self.agents]
        ceo = next((service for service in services if service.agent.id == "ceo"), None)
        messages: list[ChatMessage] = []
        model_usage = {agent.id: agent.model for agent in self.agents}
        if ceo:
            messages.append(ceo.build_response(channel_id, instruction, history))
        for _round in range(self.max_rounds):
            for service in services:
                if service.agent.id != "ceo":
                    messages.append(service.build_response(channel_id, instruction, history + messages))
        if isinstance(ceo, CEODepartment):
            messages.append(ceo.summarize(channel_id, instruction, messages))
        return DiscussionResult(messages=messages, model_usage=model_usage)

    async def discuss_ai(self, channel_id: str, instruction: str, history: list[ChatMessage]) -> DiscussionResult:
        messages: list[ChatMessage] = []
        model_usage = {agent.id: agent.model for agent in self.agents}
        working_history = history + [ChatMessage(channel_id=channel_id, sender_type="user", content=instruction)]
        for _ in range(min(3, len(self.agents))):
            agent = self.select_next_agent(working_history + messages, len(messages))
            if not agent and not messages:
                agent = self._default_responder()
            if not agent:
                break
            message = await self._service_for(agent).build_ai_response(channel_id, instruction, working_history + messages)
            messages.append(message)
        return DiscussionResult(messages=messages, model_usage=model_usage)

    async def continue_discussion(self, channel_id: str, history: list[ChatMessage], turn_index: int = 0) -> ChatMessage:
        agent = self.select_next_agent(history, turn_index)
        if not agent:
            return ChatMessage(channel_id=channel_id, sender_type="system", sender_name="System", status="sent", content="Tidak ada agent yang perlu menanggapi konteks saat ini.")
        latest = history[-1].content if history else "Lanjutkan diskusi kantor virtual secara proaktif."
        return await self._service_for(agent).build_ai_response(channel_id, latest, history)

    def select_next_agent(self, history: list[ChatMessage], turn_index: int = 0) -> AgentConfig | None:
        if not self.agents:
            return None
        latest = history[-1].content.lower() if history else ""
        mentioned = self._mentioned_agents(latest)
        if mentioned:
            return mentioned[turn_index % len(mentioned)]

        recent_agent_ids = [message.agent_id for message in history[-3:] if message.agent_id]
        if len(recent_agent_ids) >= 2 and len(set(recent_agent_ids)) == 1:
            return None

        scored = [(self._score(agent, latest), agent) for agent in self.agents]
        relevant = [agent for score, agent in scored if score > 0 and agent.id not in recent_agent_ids[-1:]]
        if relevant:
            return relevant[turn_index % len(relevant)]

        if any(word in latest for word in ["lanjut", "diskusi", "menurut", "bagaimana", "ide", "saran", "rencana"]):
            return self.agents[turn_index % len(self.agents)]
        return None

    def _mentioned_agents(self, text: str) -> list[AgentConfig]:
        matches = []
        for agent in self.agents:
            handles = {f"@{agent.id.lower()}", f"@{agent.role.lower()}", f"@{agent.name.lower().replace(' agent', '').replace(' ', '-')}", f"@{agent.name.lower().replace(' ', '-')}", f"@{agent.name.lower().replace(' ', '')}"}
            if any(handle in text for handle in handles):
                matches.append(agent)
        return matches

    def _score(self, agent: AgentConfig, text: str) -> int:
        words = KEYWORDS.get(agent.id, set()) | {agent.department.lower(), agent.role.lower(), agent.name.lower().replace(" agent", "")}
        return sum(1 for word in words if word and word in text)

    def _default_responder(self) -> AgentConfig | None:
        return next((agent for agent in self.agents if agent.id == "ceo"), self.agents[0] if self.agents else None)

    def _service_for(self, agent: AgentConfig) -> DepartmentService:
        mapping = {"ceo": CEODepartment, "finance": FinanceDepartment, "marketing": MarketingDepartment, "admin": AdminDepartment}
        return mapping.get(agent.id, AdminDepartment)(agent, self.llm_client)
