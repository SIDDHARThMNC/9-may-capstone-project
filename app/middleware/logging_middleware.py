import time
import logging
from datetime import datetime
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.database import get_database

# File logger setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("expense_tracker")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log every request and store in MongoDB logs collection."""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = round((time.time() - start_time) * 1000, 2)

        log_data = {
            "level": "INFO",
            "method": request.method,
            "path": str(request.url.path),
            "status_code": response.status_code,
            "process_time_ms": process_time,
            "timestamp": datetime.utcnow(),
        }

        # Log to file
        logger.info(
            f"{request.method} {request.url.path} -> {response.status_code} ({process_time}ms)"
        )

        # Store log in MongoDB (non-blocking, best-effort)
        try:
            db = get_database()
            await db["logs"].insert_one(log_data)
        except Exception:
            pass  # Never let logging break the request

        return response
