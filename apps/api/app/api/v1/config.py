from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import SystemSetting
from app.schemas.chat import WidgetConfigResponse
from app.services.seed import DEFAULT_WIDGET_CONFIG

router = APIRouter(prefix="/config", tags=["config"])


@router.get("/widget", response_model=WidgetConfigResponse)
def get_widget_config(db: Session = Depends(get_db)):
    setting = db.get(SystemSetting, "widget_config")
    data = setting.value if setting and setting.value else DEFAULT_WIDGET_CONFIG
    return WidgetConfigResponse(**data)
