from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class LogEntry(BaseModel):
    level: str
    message: str
    method: Optional[str] = None
    path: Optional[str] = None
    status_code: Optional[int] = None
    process_time_ms: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"json_encoders": {datetime: lambda v: v.isoformat()}}
