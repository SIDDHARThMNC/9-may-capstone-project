from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, UploadFile, File, status
from app.database import get_database
from app.models.expense import ExpenseCreate, ExpenseUpdate
from app.services import expense_service
from app.utils.csv_parser import parse_csv_content

router = APIRouter(prefix="/api/expenses", tags=["Expenses"])


# ─── GET /api/expenses ───────────────────────────────────────────────────────

@router.get("", summary="Get all expenses with pagination & filters")
async def get_all_expenses(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    search: Optional[str] = Query(None),
):
    db = get_database()
    result = await expense_service.get_all_expenses(
        db, page, limit, category, start_date, end_date, search
    )
    return {"success": True, **result}


# ─── GET /api/expenses/stats  (must be before /{expense_id}) ─────────────────

@router.get("/stats", summary="Get expense statistics")
async def get_stats():
    db = get_database()
    data = await expense_service.get_stats(db)
    return {"success": True, "data": data}


# ─── POST /api/expenses/upload-csv  (must be before /{expense_id}) ───────────

@router.post(
    "/upload-csv",
    status_code=status.HTTP_201_CREATED,
    summary="Upload expenses via CSV file",
)
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are accepted")

    content = await file.read()
    records, errors = parse_csv_content(content)

    if not records:
        raise HTTPException(
            status_code=400,
            detail={"message": "No valid records found", "errors": errors},
        )

    db = get_database()
    inserted_count = await expense_service.bulk_insert_expenses(db, records)

    return {
        "success": True,
        "message": f"Successfully inserted {inserted_count} expense(s)",
        "data": {
            "inserted": inserted_count,
            "skipped": len(records) - inserted_count,
            "parse_errors": errors,
        },
    }


# ─── POST /api/expenses ──────────────────────────────────────────────────────

@router.post("", status_code=status.HTTP_201_CREATED, summary="Create a new expense")
async def create_expense(payload: ExpenseCreate):
    db = get_database()
    expense = await expense_service.create_expense(db, payload)
    return {"success": True, "data": expense}


# ─── GET /api/expenses/{id} ──────────────────────────────────────────────────

@router.get("/{expense_id}", summary="Get a single expense by ID")
async def get_expense(expense_id: str):
    db = get_database()
    expense = await expense_service.get_expense_by_id(db, expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"success": True, "data": expense}


# ─── PUT /api/expenses/{id} ──────────────────────────────────────────────────

@router.put("/{expense_id}", summary="Update an expense")
async def update_expense(expense_id: str, payload: ExpenseUpdate):
    db = get_database()
    expense = await expense_service.update_expense(db, expense_id, payload)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"success": True, "data": expense}


# ─── DELETE /api/expenses/{id} ───────────────────────────────────────────────

@router.delete("/{expense_id}", summary="Delete an expense")
async def delete_expense(expense_id: str):
    db = get_database()
    expense = await expense_service.delete_expense(db, expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"success": True, "message": "Expense deleted successfully", "data": expense}
