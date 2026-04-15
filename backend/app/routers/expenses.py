import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select

from app.dependencies import DB, CurrentUser
from app.models import Category, Expense
from app.schemas import ExpenseCreate, ExpenseReport, ExpenseResponse, ExpenseUpdate

router = APIRouter(prefix="/expenses", tags=["Expenses"])


@router.post(
    "/", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED
)
async def create_expense(data: ExpenseCreate, db: DB, user: CurrentUser):
    category = await db.get(Category, data.category_id)
    if not category or category.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid category"
        )
    expense = Expense(**data.model_dump(), user_id=user.id)
    db.add(expense)
    await db.commit()
    await db.refresh(expense)
    return expense


@router.get("/report", response_model=ExpenseReport)
async def expense_report(
    db: DB,
    user: CurrentUser,
    start_date: Optional[datetime.date] = Query(default=None),
    end_date: Optional[datetime.date] = Query(default=None),
    category_id: Optional[int] = Query(default=None),
):
    query = select(Expense).where(Expense.user_id == user.id)
    if start_date:
        query = query.where(Expense.date >= start_date)
    if end_date:
        query = query.where(Expense.date <= end_date)
    if category_id:
        query = query.where(Expense.category_id == category_id)
    result = await db.execute(query)
    expenses = result.scalars().all()
    total = sum(float(e.amount) for e in expenses)
    return ExpenseReport(expenses=expenses, total=total)


@router.get("/", response_model=list[ExpenseResponse])
async def list_expenses(db: DB, user: CurrentUser):
    result = await db.execute(
        select(Expense).where(Expense.user_id == user.id)
    )
    return result.scalars().all()


@router.get("/{expense_id}", response_model=ExpenseResponse)
async def get_expense(expense_id: int, db: DB, user: CurrentUser):
    expense = await db.get(Expense, expense_id)
    if not expense or expense.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found"
        )
    return expense


@router.put("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: int, data: ExpenseUpdate, db: DB, user: CurrentUser
):
    expense = await db.get(Expense, expense_id)
    if not expense or expense.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found"
        )
    update_data = data.model_dump(exclude_unset=True)
    if "category_id" in update_data:
        category = await db.get(Category, update_data["category_id"])
        if not category or category.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid category",
            )
    for key, value in update_data.items():
        setattr(expense, key, value)
    await db.commit()
    await db.refresh(expense)
    return expense


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(expense_id: int, db: DB, user: CurrentUser):
    expense = await db.get(Expense, expense_id)
    if not expense or expense.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found"
        )
    await db.delete(expense)
    await db.commit()
