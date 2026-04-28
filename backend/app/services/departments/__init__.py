from app.services.departments.admin import AdminDepartment
from app.services.departments.base import DepartmentService
from app.services.departments.ceo import CEODepartment
from app.services.departments.finance import FinanceDepartment
from app.services.departments.marketing import MarketingDepartment

__all__ = [
    "AdminDepartment",
    "CEODepartment",
    "DepartmentService",
    "FinanceDepartment",
    "MarketingDepartment",
]
