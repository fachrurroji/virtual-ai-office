from app.models import ChatMessage
from app.services.departments.base import DepartmentService


class AdminDepartment(DepartmentService):
    def compose(self, instruction: str, history: list[ChatMessage]) -> str:
        return (
            "Dari sisi Admin, kita perlu merapikan channel, notulen keputusan, daftar task terkait, status agent, "
            "dan memastikan konfigurasi endpoint/model terdokumentasi dengan aman."
        )
