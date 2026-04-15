from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.dependencies import DB, CurrentUser
from app.models import Category
from app.schemas import CategoryCreate, CategoryResponse, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post(
    "/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED
)
async def create_category(data: CategoryCreate, db: DB, user: CurrentUser):
    category = Category(name=data.name, user_id=user.id)
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


@router.get("/", response_model=list[CategoryResponse])
async def list_categories(db: DB, user: CurrentUser):
    result = await db.execute(
        select(Category).where(Category.user_id == user.id)
    )
    return result.scalars().all()


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(category_id: int, db: DB, user: CurrentUser):
    category = await db.get(Category, category_id)
    if not category or category.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )
    return category


@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int, data: CategoryUpdate, db: DB, user: CurrentUser
):
    category = await db.get(Category, category_id)
    if not category or category.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )
    category.name = data.name
    await db.commit()
    await db.refresh(category)
    return category


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(category_id: int, db: DB, user: CurrentUser):
    category = await db.get(Category, category_id)
    if not category or category.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )
    await db.delete(category)
    await db.commit()
