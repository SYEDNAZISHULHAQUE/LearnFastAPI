"""Read-only reports on the stock you hold."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Product
from schemas import CategorySummary, InventorySummary, ProductResponse

router = APIRouter(
    prefix="/inventory", tags=["Inventory"], dependencies=[Depends(get_current_user)]
)


@router.get("/summary", response_model=InventorySummary)
def inventory_summary(db: Session = Depends(get_db)):
    """Product count, units and stock value, in total and per category."""
    rows = db.execute(
        select(
            Product.category,
            func.count(Product.id),
            func.sum(Product.quantity),
            func.sum(Product.price * Product.quantity),
        )
        .group_by(Product.category)
        .order_by(Product.category)
    ).all()
    return InventorySummary(
        total_products=sum(row[1] for row in rows),
        total_units=sum(row[2] for row in rows),
        total_stock_value=round(sum(row[3] for row in rows), 2),
        categories=[
            CategorySummary(
                category=name, products=count, units=units, stock_value=round(value, 2)
            )
            for name, count, units, value in rows
        ],
    )


@router.get("/low-stock", response_model=list[ProductResponse])
def low_stock(
    threshold: Annotated[int, Query(ge=0)] = 10, db: Session = Depends(get_db)
):
    """Products with this many units or fewer, lowest first."""
    return db.scalars(
        select(Product)
        .where(Product.quantity <= threshold)
        .order_by(Product.quantity, Product.id)
    ).all()
