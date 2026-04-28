from app.models import ChatMessage
from app.services.departments.base import DepartmentService, recent_context


class CEODepartment(DepartmentService):
    def compose(self, instruction: str, history: list[ChatMessage]) -> str:
        return (
            f"Saya arahkan diskusi agar tetap fokus pada prioritas bisnis. Arahan utama: {instruction}. "
            f"Konteks terakhir: {recent_context(history)}. Tim silakan beri masukan sesuai kompetensi."
        )

    def summarize(self, channel_id: str, instruction: str, messages: list[ChatMessage]) -> ChatMessage:
        active_agents = [message.sender_name for message in messages if message.sender_type == "agent" and message.agent_id != "ceo"]
        names = ", ".join(dict.fromkeys(active_agents)) or "tim"
        return ChatMessage(
            channel_id=channel_id,
            sender_type="agent",
            sender_name=self.agent.name,
            agent_id=self.agent.id,
            role=self.agent.role,
            content=(
                f"Ringkasan CEO: diskusi untuk '{instruction}' sudah cukup. Masukan dari {names} akan dijadikan dasar rencana berikutnya, "
                "dan pembahasan yang melebar dihentikan agar tim tetap fokus."
            ),
        )
