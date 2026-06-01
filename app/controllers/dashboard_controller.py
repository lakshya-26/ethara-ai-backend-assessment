from fastapi import APIRouter, Depends

from app.dependencies import get_dashboard_service
from app.schemas import DashboardSummary
from app.services.order_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(service: DashboardService = Depends(get_dashboard_service)):
    return service.get_summary()
