from app.models import AgentConfig, ChatMessage
from app.services.orchestrator import OfficeOrchestrator


def test_selects_mentioned_agent_first():
    agents = [
        AgentConfig(id="ceo", name="CEO Agent", department="Executive", role="CEO", api_key="x"),
        AgentConfig(id="finance", name="Finance Agent", department="Finance", role="FIN", api_key="x"),
        AgentConfig(id="marketing", name="Marketing Agent", department="Marketing", role="MKT", api_key="x"),
    ]
    orchestrator = OfficeOrchestrator(agents)
    history = [ChatMessage(channel_id="general", sender_type="user", content="@finance berapa budget MVP?")]

    selected = orchestrator.select_next_agent(history, turn_index=0)

    assert selected.id == "finance"


def test_returns_none_when_context_not_relevant_after_all_agents_seen():
    agents = [
        AgentConfig(id="finance", name="Finance Agent", department="Finance", role="FIN", api_key="x"),
    ]
    orchestrator = OfficeOrchestrator(agents)
    history = [
        ChatMessage(channel_id="general", sender_type="user", content="tolong cek budget"),
        ChatMessage(channel_id="general", sender_type="agent", agent_id="finance", sender_name="Finance Agent", role="FIN", content="Budget sudah saya jawab."),
        ChatMessage(channel_id="general", sender_type="agent", agent_id="finance", sender_name="Finance Agent", role="FIN", content="Budget sudah saya jawab lagi."),
    ]

    selected = orchestrator.select_next_agent(history, turn_index=0)

    assert selected is None
