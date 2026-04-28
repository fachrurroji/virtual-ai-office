from app.models import ChatMessage
from app.services.departments.base import DepartmentService


class FinanceDepartment(DepartmentService):
    def compose(self, instruction: str, history: list[ChatMessage]) -> str:
        return (
            "Dari sisi Finance, saya sarankan menetapkan budget MVP, memisahkan biaya model AI per agent, "
            "mencatat estimasi operasional PostgreSQL/hosting, dan membuat batas pengeluaran token per diskusi."
        )
