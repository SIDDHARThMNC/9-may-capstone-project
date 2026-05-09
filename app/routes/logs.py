from fastapi import APIRouter, Query
from app.database import get_database

router = APIRouter(prefix="/api/logs", tags=["Logs"])


@router.get("", summary="Get stored request logs from MongoDB")
async def get_logs(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    db = get_database()
    skip = (page - 1) * limit
    cursor = db["logs"].find({}, {"_id": 0}).sort("timestamp", -1).skip(skip).limit(limit)
    logs = await cursor.to_list(length=limit)
    total = await db["logs"].count_documents({})
    return {
        "success": True,
        "data": logs,
        "pagination": {"total": total, "page": page, "limit": limit},
    }
