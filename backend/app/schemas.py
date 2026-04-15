import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime.datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class CategoryUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class CategoryResponse(BaseModel):
    id: int
    name: str
    created_at: datetime.datetime

    model_config = {"from_attributes": True}


class ExpenseCreate(BaseModel):
    amount: float = Field(gt=0)
    date: datetime.date
    description: Optional[str] = Field(default=None, max_length=500)
    category_id: int


class ExpenseUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0)
    date: Optional[datetime.date] = None
    description: Optional[str] = Field(default=None, max_length=500)
    category_id: Optional[int] = None


class ExpenseResponse(BaseModel):
    id: int
    amount: float
    date: datetime.date
    description: Optional[str]
    category_id: int
    created_at: datetime.datetime

    model_config = {"from_attributes": True}


class ExpenseReport(BaseModel):
    expenses: list[ExpenseResponse]
    total: float
