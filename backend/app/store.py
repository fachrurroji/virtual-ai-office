from __future__ import annotations

from app.models import AgentConfig, Channel, ChatMessage, MemoryItem, Project, TaskItem


class InMemoryStore:
    def __init__(self) -> None:
        self.projects = [Project(id="office", name="AI Company", description="Virtual AI Agency")]
        self.channels = [
            Channel(id="general", project_id="office", name="general", description="General discussion"),
            Channel(id="planning", project_id="office", name="planning", description="Planning and strategy"),
            Channel(id="finance", project_id="office", name="finance", description="Budget and finance"),
            Channel(id="marketing", project_id="office", name="marketing", description="Marketing execution"),
        ]
        self.agents = [
            AgentConfig(id="ceo", name="CEO Agent", department="Executive", role="CEO", goal="Menjaga arah strategi", endpoint="http://localhost:20128/v1", api_key="sk-5e0cc11fa587ef50-mrl609-7c76fa2a", model="oji-combo", avatar="https://i.pravatar.cc/120?img=12"),
            AgentConfig(id="finance", name="Finance Agent", department="Finance", role="FIN", goal="Mengelola budget", endpoint="http://localhost:20128/v1", api_key="sk-5e0cc11fa587ef50-mrl609-7c76fa2a", model="full-gpt", avatar="https://i.pravatar.cc/120?img=32"),
            AgentConfig(id="marketing", name="Marketing Agent", department="Marketing", role="MKT", goal="Menyusun strategi growth", endpoint="http://localhost:20128/v1", api_key="sk-5e0cc11fa587ef50-mrl609-7c76fa2a", model="flagship", avatar="https://i.pravatar.cc/120?img=47"),
            AgentConfig(id="admin", name="Admin Agent", department="Operations", role="ADM", goal="Merapikan operasional", endpoint="http://localhost:20128/v1", api_key="sk-5e0cc11fa587ef50-mrl609-7c76fa2a", model="test-kiro", avatar="https://i.pravatar.cc/120?img=5"),
        ]
        self.messages: dict[str, list[ChatMessage]] = {channel.id: [] for channel in self.channels}
        self.memories: list[MemoryItem] = []
        self.turns: dict[str, int] = {}
        self.tasks: list[TaskItem] = [
            TaskItem(title="Setup Project Structure", agent_id="admin", status="Done", progress=100),
            TaskItem(title="Agent Config API", agent_id="ceo", status="In Progress", progress=70),
            TaskItem(title="Memory Pipeline", agent_id="admin", status="To Do", progress=10),
        ]

    def add_message(self, message: ChatMessage) -> None:
        self.messages.setdefault(message.channel_id, []).append(message)

    def summarize_memory(self, channel_id: str) -> MemoryItem | None:
        channel_messages = self.messages.get(channel_id, [])
        if len(channel_messages) < 3:
            return None
        last_messages = channel_messages[-6:]
        summary = " ".join(message.content for message in last_messages)[0:500]
        memory = MemoryItem(
            channel_id=channel_id,
            title=f"Ringkasan {channel_id}",
            summary=summary,
            source_message_ids=[message.id for message in last_messages],
        )
        self.memories.append(memory)
        return memory


store = InMemoryStore()


