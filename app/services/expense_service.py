from datetime import datetime
from typing import Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.expense import ExpenseCreate, ExpenseUpdate, expense_helper


async def create_expense(db: AsyncIOMotorDatabase, data: ExpenseCreate) -> dict:
    doc = data.model_dump()
    doc["created_at"] = datetime.utcnow()
    doc["updated_at"] = datetime.utcnow()
    result = await db["expenses"].insert_one(doc)
    created = await db["expenses"].find_one({"_id": result.inserted_id})
    return expense_helper(created)


async def get_all_expenses(
    db: AsyncIOMotorDatabase,
    page: int = 1,
    limit: int = 10,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    search: Optional[str] = None,
) -> dict:
    limit = min(limit, 100)
    skip = (page - 1) * limit
    query = {}

    if category:
        query["category"] = category
    if start_date or end_date:
        query["date"] = {}
        if start_date:
            query["date"]["$gte"] = start_date
        if end_date:
            query["date"]["$lte"] = end_date
    if search:
        query["title"] = {"$regex": search, "$options": "i"}

    cursor = db["expenses"].find(query).sort("date", -1).skip(skip).limit(limit)
    expenses = [expense_helper(e) async for e in cursor]
    total = await db["expenses"].count_documents(query)

    return {
        "data": expenses,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "pages": -(-total // limit),  # ceiling division
        },
    }


async def get_expense_by_id(db: AsyncIOMotorDatabase, expense_id: str) -> Optional[dict]:
    if not ObjectId.is_valid(expense_id):
        return None
    doc = await db["expenses"].find_one({"_id": ObjectId(expense_id)})
    return expense_helper(doc) if doc else None


async def update_expense(
    db: AsyncIOMotorDatabase, expense_id: str, data: ExpenseUpdate
) -> Optional[dict]:
    if not ObjectId.is_valid(expense_id):
        return None
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    if not update_data:
        return await get_expense_by_id(db, expense_id)
    update_data["updated_at"] = datetime.utcnow()
    result = await db["expenses"].find_one_and_update(
        {"_id": ObjectId(expense_id)},
        {"$set": update_data},
        return_document=True,
    )
    return expense_helper(result) if result else None


async def delete_expense(db: AsyncIOMotorDatabase, expense_id: str) -> Optional[dict]:
    if not ObjectId.is_valid(expense_id):
        return None
    doc = await db["expenses"].find_one_and_delete({"_id": ObjectId(expense_id)})
    return expense_helper(doc) if doc else None


async def get_stats(db: AsyncIOMotorDatabase) -> dict:
    # Total count and amount
    pipeline_total = [
        {"$group": {"_id": None, "total_expenses": {"$sum": 1}, "total_amount": {"$sum": "$amount"}}}
    ]
    total_result = await db["expenses"].aggregate(pipeline_total).to_list(1)
    overview = total_result[0] if total_result else {"total_expenses": 0, "total_amount": 0}

    # By category
    pipeline_cat = [
        {"$group": {"_id": "$category", "count": {"$sum": 1}, "total_amount": {"$sum": "$amount"}}},
        {"$sort": {"total_amount": -1}},
    ]
    by_category = await db["expenses"].aggregate(pipeline_cat).to_list(None)

    # Monthly (last 12 months)
    from datetime import timedelta
    one_year_ago = datetime.utcnow() - timedelta(days=365)
    pipeline_monthly = [
        {"$match": {"date": {"$gte": one_year_ago}}},
        {
            "$group": {
                "_id": {"year": {"$year": "$date"}, "month": {"$month": "$date"}},
                "count": {"$sum": 1},
                "total_amount": {"$sum": "$amount"},
            }
        },
        {"$sort": {"_id.year": 1, "_id.month": 1}},
    ]
    monthly = await db["expenses"].aggregate(pipeline_monthly).to_list(None)

    return {
        "total_expenses": overview.get("total_expenses", 0),
        "total_amount": overview.get("total_amount", 0),
        "by_category": by_category,
        "monthly": monthly,
    }


async def bulk_insert_expenses(db: AsyncIOMotorDatabase, records: list) -> int:
    if not records:
        return 0
    result = await db["expenses"].insert_many(records, ordered=False)
    return len(result.inserted_ids)
