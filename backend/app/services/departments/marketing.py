from app.models import ChatMessage
from app.services.departments.base import DepartmentService


class MarketingDepartment(DepartmentService):
    def compose(self, instruction: str, history: list[ChatMessage]) -> str:
        return (
            "Dari sisi Marketing, positioning terbaik adalah kantor virtual AI yang membantu founder mengubah arahan menjadi diskusi, "
            "keputusan, dan memory perusahaan. MVP perlu demo chat multi-agent yang terasa hidup."
        )
