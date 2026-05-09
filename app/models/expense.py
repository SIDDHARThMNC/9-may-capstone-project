from __future__ import annotations

from datetime import datetime
from typing import Optional, List
from enum import Enum
from pydantic import BaseModel, Field, field_validator
from bson import ObjectId


class CategoryEnum(str, Enum):
    food = "Food"
    transport = "Transport"
    entertainment = "Entertainment"
    health = "Health"
    shopping = "Shopping"
    bills = "Bills"
    other = "Other"


class ExpenseCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    amount: float = Field(..., gt=0, description="Must be positive")
    category: CategoryEnum = Field(default=CategoryEnum.other)
    description: Optional[str] = Field(None, max_length=500)
    date: Optional[datetime] = Field(default_factory=datetime.utcnow)

    @field_validator("title")
    @classmethod
    def title_strip(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Title must not be blank")
        return v.strip()

    model_config = {"json_encoders": {datetime: lambda v: v.isoformat()}}


class ExpenseUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    amount: Optional[float] = Field(None, gt=0)
    category: Optional[CategoryEnum] = None
    description: Optional[str] = Field(None, max_length=500)
    date: Optional[datetime] = None


class ExpenseResponse(BaseModel):
    id: str
    title: str
    amount: float
    category: str
    description: Optional[str] = None
    date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {
        "populate_by_name": True,
        "json_encoders": {datetime: lambda v: v.isoformat()},
    }


class PaginatedExpenses(BaseModel):
    success: bool = True
    data: List[ExpenseResponse]
    pagination: dict


def expense_helper(expense: dict) -> dict:
    """Convert MongoDB document to serializable dict."""
    return {
        "id": str(expense["_id"]),
        "title": expense.get("title"),
        "amount": expense.get("amount"),
        "category": expense.get("category"),
        "description": expense.get("description"),
        "date": expense.get("date"),
        "created_at": expense.get("created_at"),
        "updated_at": expense.get("updated_at"),
    }
