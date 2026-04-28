from app.services.orchestrator import OfficeOrchestrator
from app.models import AgentConfig


def test_orchestrator_uses_each_agent_model_config():
    agents = [
        AgentConfig(id="ceo", name="CEO Agent", department="Executive", role="CEO", model="gpt-ceo", endpoint="https://ceo.example/v1", api_key="secret"),
        AgentConfig(id="finance", name="Finance Agent", department="Finance", role="Finance", model="gpt-finance", endpoint="https://finance.example/v1", api_key="secret"),
    ]
    orchestrator = OfficeOrchestrator(agents=agents, max_rounds=1)

    result = orchestrator.discuss("general", "Buat rencana budget MVP", [])

    assert [message.agent_id for message in result.messages] == ["ceo", "finance", "ceo"]
    assert result.model_usage["ceo"] == "gpt-ceo"
    assert result.model_usage["finance"] == "gpt-finance"
    assert "ringkasan ceo" in result.messages[-1].content.lower()


def test_orchestrator_marks_missing_key_agent_as_misconfigured():
    agents = [
        AgentConfig(id="ceo", name="CEO Agent", department="Executive", role="CEO", model="gpt-ceo", endpoint="https://ceo.example/v1", api_key="secret"),
        AgentConfig(id="marketing", name="Marketing Agent", department="Marketing", role="Marketing", model="gpt-mkt", endpoint="https://mkt.example/v1", api_key=""),
    ]
    orchestrator = OfficeOrchestrator(agents=agents, max_rounds=1)

    result = orchestrator.discuss("general", "Susun campaign", [])

    marketing_message = next(message for message in result.messages if message.agent_id == "marketing")
    assert marketing_message.status == "misconfigured"
    assert "api key" in marketing_message.content.lower()
